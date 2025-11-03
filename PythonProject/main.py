from fastapi import FastAPI
from transformers import pipeline,AutoTokenizer,AutoModelForSequenceClassification
import torch
from pydantic import BaseModel
from typing import List


MODEL_NAME="daekeun-ml/koelectra-small-v3-nsmc" #중립 측정가능한 모델로 수정 / 은어, 비속어? 감지 모델 찾기
DEVICE = 0 if torch.cuda.is_available() else -1

print("AI모델 로드중")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
mdl = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
classifier=pipeline(
    "sentiment-analysis",
    model=mdl,
    tokenizer=tokenizer,
    device=DEVICE,
    truncation=True
)

print("로드 완료")

app = FastAPI()

class AnalyzeRequest(BaseModel):
    texts: List[str]

MARGIN = 0.2
CONF   = 0.6

def tri_label_from_probs(p_pos, p_neg):
    if max(p_pos, p_neg) < CONF or abs(p_pos - p_neg) < MARGIN:
        return "NEUTRAL"
    return "POSITIVE" if p_pos > p_neg else "NEGATIVE"


@app.get("/")
def read_root():
    return {"Hello": "This is Python AI Server!"}

@app.post("/analyze")
def analyze_text(req : AnalyzeRequest):

    if not req.texts:
        return {"error":"not provided"}

    results = classifier(req.texts, truncation=True,return_all_scores=True)
    per_item=[]
    for item in results:
        scores = {e["label"].lower(): float(e["score"]) for e in item}
        p_pos = scores.get("1",scores.get("label_1",0.0))
        p_neg = scores.get("0",scores.get("label_2",0.0))

        binary_label = "POSITIVE" if p_pos >= p_neg else "NEGATIVE"

        label = tri_label_from_probs(p_pos, p_neg)

        per_item.append({
            "label": label,
            "score_pos": round(p_pos, 4),
            "score_neg": round(p_neg, 4),
            "label_binary": binary_label
        })


    pos = sum(1 for r in per_item if r["label"] == "POSITIVE")
    neg = sum(1 for r in per_item if r["label"] == "NEGATIVE")
    neu = sum(1 for r in per_item if r["label"] == "NEUTRAL")
    total =len(per_item)

    denom_non_neu = max(1,pos+neg)
    positive_ratio_non_neu = round(100.0 * pos / denom_non_neu, 2)

    positive_ratio_including_neu = round(100.0*pos/total,2) if total else 0.0

    return {
        "per_item": per_item,
        "summary": {
            "count": {"pos": pos, "neg": neg, "neu": neu, "total": total},
            "positive_ratio_excluding_neutral": positive_ratio_non_neu,
            "positive_ratio_including_neutral": positive_ratio_including_neu
        }
    }