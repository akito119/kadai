import math
from collections.abc import Sequence

import gradio as gr
import modle


EMOTIONS = ("喜び", "悲しみ", "期待", "驚き", "怒り", "恐れ", "嫌悪", "信頼")
CURRENT_EMOTIONS = [0.0] * len(EMOTIONS)
HISTORY_EMOTIONS = [0.0] * len(EMOTIONS)

DATA = dict()

def register_data(student_name: str, text: str) -> str:
    
    score = modle.trans_by_model(text)
    rt = emotion_chart(score)

    if student_name in DATA:
        tmp = DATA[student_name][0]
        for i in range(len(tmp)):
            tmp[i] += score[i]
        DATA[student_name] = [tmp, DATA[student_name][1] + 1]
    else :
        DATA[student_name] = [score, 1]
    return rt

def get_data(student_name: str) -> list[float]:
    if student_name in DATA:
        totals, count = DATA[student_name]
        return [total / count for total in totals]
    else:
        raise ValueError("その生徒は存在しません")

def show_history(student_name: str) -> str:
    try:
        return emotion_chart(get_data(student_name))
    except ValueError as exc:
        raise gr.Error(str(exc)) from exc

def emotion_chart(values: Sequence[float]) -> str:
    """8感情の0〜4の値を、八角形のレーダーチャートとして表示する。"""
    if len(values) != len(EMOTIONS):
        raise ValueError("感情の値は8個必要です")

    scores = [float(value) for value in values]
    if any(not math.isfinite(score) or not 0 <= score <= 4 for score in scores):
        raise ValueError("感情の値はそれぞれ0〜4で指定してください")

    center = 220
    radius = 120

    def point(distance: float, index: int) -> tuple[float, float]:
        angle = -math.pi / 2 + index * 2 * math.pi / len(EMOTIONS)
        return center + distance * math.cos(angle), center + distance * math.sin(angle)

    def polygon(distance_by_index: Sequence[float]) -> str:
        return " ".join(
            f"{x:.1f},{y:.1f}"
            for index, distance in enumerate(distance_by_index)
            for x, y in [point(distance, index)]
        )

    rings = "".join(
        f'<polygon points="{polygon([radius * level] * len(EMOTIONS))}" '
        'fill="none" stroke="#d1d5db" />'
        for level in (0.25, 0.5, 0.75, 1.0)
    )
    axes = "".join(
        f'<line x1="{center}" y1="{center}" x2="{x:.1f}" y2="{y:.1f}" '
        'stroke="#d1d5db" />'
        for index in range(len(EMOTIONS))
        for x, y in [point(radius, index)]
    )
    anchors = ("middle", "start", "middle", "start", "middle", "end", "middle", "end")
    labels = "".join(
        f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="{anchor}" '
        f'font-size="14" fill="#374151">{emotion} {score:.2f}</text>'
        for index, (emotion, score, anchor) in enumerate(zip(EMOTIONS, scores, anchors))
        for x, y in [point(160, index)]
    )
    data = polygon([radius * score / 4 for score in scores])
    return (
        '<svg viewBox="0 0 440 440" style="width: 100%; max-width: 440px;" '
        'role="img" aria-label="8感情のレーダーチャート" '
        'xmlns="http://www.w3.org/2000/svg">'
        f'{rings}{axes}'
        f'<polygon points="{data}" fill="#3b82f6" fill-opacity="0.35" '
        'stroke="#2563eb" stroke-width="2" />'
        f'{labels}</svg>'
    )




with gr.Blocks() as demo:
    with gr.Tab("今の発言"):
        student_name = gr.Textbox(label="生徒名")
        utterance = gr.Textbox(label="発言", lines=4)
        display_button = gr.Button("表示")
        current_chart = gr.HTML(emotion_chart(CURRENT_EMOTIONS))
        display_button.click(
            fn=register_data,
            inputs=[student_name, utterance],
            outputs=current_chart,
        )

    with gr.Tab("これまでの記録"):
        history_student_name = gr.Textbox(label="生徒名")
        history_button = gr.Button("表示")
        history_chart = gr.HTML(emotion_chart(HISTORY_EMOTIONS))
        history_button.click(
            fn=show_history,
            inputs=history_student_name,
            outputs=history_chart,
        )


if __name__ == "__main__":
    demo.launch()
