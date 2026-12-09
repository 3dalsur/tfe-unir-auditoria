import json
import os
from django.http import JsonResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import Evaluation
from .data import QUESTIONS,INDICATORS
LEVELS=[(1,1.79,"Inexistente"),(1.8,2.59,"Inicial"),(2.6,3.39,"Definido"),(3.4,4.19,"Implantado"),(4.2,5,"Optimizado")]
def maturity(x):
    for a,b,n in LEVELS:
        if a<=x<=b:return n
    return "Sin datos"
def score_indicator(value,target):
    if target in (None,0) or value is None:return None
    ratio=value/target
    return 5 if ratio>=1 else 4 if ratio>=.9 else 3 if ratio>=.75 else 2 if ratio>=.5 else 1
def calculate(ans,inds):
    components=sorted(set(q['component'] for q in QUESTIONS if q['component']))
    out={}; all_scores=[]
    for c in components:
        a=[ans.get(q['code'],{}).get('score') for q in QUESTIONS if q['section']=='A' and q['component']==c]
        b=[ans.get(q['code'],{}).get('score') for q in QUESTIONS if q['section']=='B' and q['component']==c]
        a=[x for x in a if isinstance(x,(int,float))]; b=[x for x in b if isinstance(x,(int,float))]
        ir=[]
        for i in INDICATORS:
            if i['component']==c:
                d=inds.get(i['code'],{}); num=d.get('numerator'); den=d.get('denominator'); target=d.get('target')
                val=(num/den*100) if isinstance(num,(int,float)) and isinstance(den,(int,float)) and den else None
                sc=score_indicator(val,target);
                if sc:ir.append(sc)
        parts=[(sum(a)/len(a),.5) if a else None,(sum(b)/len(b),.3) if b else None,(sum(ir)/len(ir),.2) if ir else None]
        parts=[p for p in parts if p]; total=sum(w for _,w in parts); score=sum(v*w for v,w in parts)/total if total else 0
        out[c]={'score':round(score,2),'level':maturity(score),'A':round(sum(a)/len(a),2) if a else None,'B':round(sum(b)/len(b),2) if b else None,'IRC':round(sum(ir)/len(ir),2) if ir else None}
        if score:all_scores.append(score)
    global_score=round(sum(all_scores)/len(all_scores),2) if all_scores else 0
    low=[{'code':q['code'],'item':q['item'],'score':ans.get(q['code'],{}).get('score')} for q in QUESTIONS if ans.get(q['code'],{}).get('score') in (1,2)]
    return {'components':out,'global_score':global_score,'global_level':maturity(global_score),'low_items':low}
def home(request):return render(request,'evaluaciones/home.html',{'evaluations':Evaluation.objects.order_by('-created_at')[:20]})
def num(v):
    try:return float(v.replace(',','.')) if v not in ('',None) else None
    except:return None
def new_evaluation(request):
    if request.method=='POST':
        ans={}
        for q in QUESTIONS:
            raw=request.POST.get('score_'+q['code'],''); score=None if raw in ('','N/A') else int(raw)
            ans[q['code']]={'score':score,'na':raw=='N/A','observation':request.POST.get('obs_'+q['code'],'').strip()}
        inds={}
        for i in INDICATORS: inds[i['code']]={'numerator':num(request.POST.get('num_'+i['code'])),'denominator':num(request.POST.get('den_'+i['code'])),'target':num(request.POST.get('target_'+i['code']))}
        res=calculate(ans,inds)
        e=Evaluation.objects.create(entity=request.POST['entity'],unit=request.POST['unit'],informant=request.POST['informant'],application_date=request.POST['application_date'],period=request.POST['period'],auditor=request.POST['auditor'],answers=ans,indicators=inds,results=res)
        return redirect('evaluaciones:result',pk=e.pk)
    return render(request,'evaluaciones/form.html',{'questions':QUESTIONS,'indicators':INDICATORS,'today':timezone.localdate().isoformat()})
def result(request,pk):
    e=get_object_or_404(Evaluation,pk=pk); chart=json.dumps({'labels':list(e.results['components'].keys()),'values':[x['score'] for x in e.results['components'].values()]})
    return render(request,'evaluaciones/result.html',{'e':e,'chart':chart})
@require_POST
def generate_ai_report(request, pk):

    e = get_object_or_404(Evaluation, pk=pk)
    data = e.results

    fallback = f"""
INFORME EJECUTIVO DE CONTROL INTERNO

Resultado global: {data['global_score']}/5 ({data['global_level']}).

Hallazgos prioritarios: {len(data['low_items'])} ítems obtuvieron puntaje 1 o 2.

Se recomienda asignar responsable, plazo y evidencia verificable a cada acción de mejora.

Conclusión: el nivel obtenido debe interpretarse junto con la evidencia documental y las observaciones del auditor.
"""

    key = os.getenv("GEMINI_API_KEY")

    if key:

        try:

            from google import genai

            client = genai.Client(
                api_key=key
            )

            prompt = f"""
Actúa como Auditor Interno Senior especializado en control interno.

Genera un informe profesional en español.

Estructura:

1. Resumen ejecutivo
2. Objetivo
3. Alcance
4. Metodología
5. Resultados por componente
6. Hallazgos relevantes
7. Riesgos detectados
8. Recomendaciones
9. Plan de mejora priorizado
10. Conclusión

No inventes antecedentes.

Información disponible:

{json.dumps({
    "entidad": e.entity,
    "unidad": e.unit,
    "periodo": e.period,
    "auditor": e.auditor,
    "resultados": data
}, ensure_ascii=False)}
"""

            modelos = [
                "gemini-3.5-flash-lite",
                "gemini-3.5-flash",
            ]

            ultimo_error = None

            for modelo in modelos:

                try:

                    response = client.models.generate_content(
                        model=modelo,
                        contents=prompt
                    )

                    e.ai_report = response.text
                    break

                except Exception as ex:

                    ultimo_error = ex

            else:

                raise ultimo_error

            e.ai_report = response.text

        except Exception as ex:

            e.ai_report = (
                fallback
                + "\n\nERROR GEMINI:\n"
                + str(ex)
            )

    else:

        e.ai_report = (
            fallback
            + "\n\nNo se encontró GEMINI_API_KEY configurada."
        )

    e.save(update_fields=["ai_report"])

    return redirect(
        'evaluaciones:result',
        pk=e.pk
    )

def api_evaluations(request):

    return JsonResponse({
        'results': [
            {
                'id': e.id,
                'unit': e.unit,
                'date': e.application_date,
                'score': e.results.get('global_score'),
                'level': e.results.get('global_level')
            }
            for e in Evaluation.objects.order_by('-created_at')[:100]
        ]
    })

@require_POST
def update_notes(request, pk):

    e = get_object_or_404(
        Evaluation,
        pk=pk
    )

    e.auditor_notes = request.POST.get(
        "auditor_notes",
        ""
    ).strip()

    e.save(
        update_fields=["auditor_notes"]
    )

    return redirect(
        "evaluaciones:result",
        pk=e.pk
    )