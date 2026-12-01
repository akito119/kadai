from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline


def trans_by_model(text):
    with_model_trans = pipeline(
        task="text-classification",
        model="neuralnaut/deberta-wrime-emotions",
        function_to_apply = "none"
    )
    ana_text = with_model_trans(text, top_k=None)
    for item in ana_text:
        item["score"] *= 3.0 #もとが0 ~ 3尺度なので正規化をおこなっている https://huggingface.co/neuralnaut/deberta-wrime-emotions

    labels = ("joy", "sadness", "anticipation", "surprise", "anger", "fear", "disgust", "trust")
    label_to_score = dict()
    for item in ana_text:
        label_to_score[item["label"]] = item["score"]
    return_data = []
    for label in labels:
        return_data.append(label_to_score[label])
    m = min(return_data)
    if m < 0 :
        for i in range(len(return_data)):
            return_data[i] -= m;

    return return_data


#trans_by_model("今日はとても楽しい一日でした！")
