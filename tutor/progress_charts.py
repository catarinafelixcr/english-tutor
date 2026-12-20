"""The Plotly figures of the Progress page (Step 8). They only draw the tables of tutor/stats.py.

The colours follow docs/DESIGN.md: red and green mean only "the wrong form" and "the right form", so no chart uses them.
Everything is ink blue, from dark to light, and grey means "not enough data yet". A colour never works alone: there is
always a word or another shape too.
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from tutor import stats, style

PAPER = "#FBFAF7"
INK = "#1F2328"
SMALL_TEXT = "#6B6F76"
GRID = "#E6E3DB"
DARK_BLUE = "#2F4A6D"
MIDDLE_BLUE = "#6F8DB3"
LIGHT_BLUE = "#C3D2E6"
NOT_ENOUGH = "#C9C7C1"

# The darkest is what needs me first; "not practised yet" is only an outline.
STATUS_COLORS = {"weak": DARK_BLUE, "learning": MIDDLE_BLUE, "strong": LIGHT_BLUE, "new": PAPER}
STATUS_LINES = {"weak": DARK_BLUE, "learning": MIDDLE_BLUE, "strong": MIDDLE_BLUE, "new": NOT_ENOUGH}
STATUS_ORDER = ["weak", "learning", "strong", "new"]

KIND_STYLES = {stats.NEW_EXERCISES: (DARK_BLUE, "circle"), stats.REVIEWS: (MIDDLE_BLUE, "diamond")}

NOT_ENOUGH_TEXT = "not enough data yet"


def make_percent(accuracy):
    return str(round(100 * accuracy)) + "%"


def apply_the_look(figure, height):
    figure.update_layout(height=height, margin={"l": 10, "r": 10, "t": 30, "b": 10}, paper_bgcolor=PAPER,
                         plot_bgcolor=PAPER, font={"color": INK, "size": 14},
                         hoverlabel={"bgcolor": "#FFFFFF", "font": {"color": INK}},
                         legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0, "title": None},
                         barcornerradius=4)
    # automargin: the margin grows with the labels, so a long category name is never cut.
    figure.update_xaxes(gridcolor=GRID, zeroline=False, tickfont={"color": SMALL_TEXT}, automargin=True)
    figure.update_yaxes(gridcolor=GRID, zeroline=False, tickfont={"color": SMALL_TEXT}, automargin=True)

    return figure


def make_level_chart(level_table):
    # One bar per level. Grey with "not enough data yet" under 5 answers.
    labels = []
    lengths = []
    colors = []
    texts = []
    hover_texts = []

    for level_row in level_table.to_dict("records"):
        labels.append(level_row["level"] + " · " + count_answers_text(level_row["answers"]))

        if level_row["answers"] == 0:
            lengths.append(0)
            colors.append(NOT_ENOUGH)
            texts.append(NOT_ENOUGH_TEXT)
            hover_texts.append("no answers")
            continue

        percent = make_percent(level_row["accuracy"])
        lengths.append(level_row["accuracy"])
        hover_texts.append(percent + " right, " + str(level_row["skills"]) + " skills, "
                           + count_answers_text(level_row["answers"]))

        if level_row["enough"]:
            colors.append(DARK_BLUE)
            texts.append(percent)
        else:
            colors.append(NOT_ENOUGH)
            texts.append(NOT_ENOUGH_TEXT)

    figure = go.Figure(go.Bar(x=lengths, y=labels, orientation="h", marker={"color": colors}, text=texts, width=0.45,
                              textposition="outside", textfont={"color": INK}, cliponaxis=False, hovertext=hover_texts,
                              hoverinfo="text"))
    figure.update_xaxes(range=[0, 1.18], tickvals=[0, 0.25, 0.5, 0.75, 1], tickformat=".0%")
    figure.update_yaxes(autorange="reversed", showgrid=False, tickfont={"color": INK})

    return apply_the_look(figure, 250)


def count_answers_text(answer_count):
    if answer_count == 1:
        return "1 answer"

    return str(answer_count) + " answers"


def make_skill_map_chart(map_table):
    # One square per skill, one line per category. customdata = the skill id, so a click can open the lesson.
    figure = go.Figure()

    for status in STATUS_ORDER:
        status_rows = map_table[map_table["status"] == status]
        hover_texts = []
        marks = []

        for map_row in status_rows.to_dict("records"):
            hover_text = map_row["name"] + " (" + map_row["level"] + "): " + style.status_words(status)

            if map_row["answers"] > 0:
                hover_text = hover_text + ", " + count_answers_text(map_row["answers"])

            if map_row["warning"]:
                hover_text = hover_text + "<br>Small mistakes in other exercises"

            hover_texts.append(hover_text)
            marks.append("!" if map_row["warning"] else "")

        text_color = INK

        if status in ["weak", "learning"]:
            text_color = "#FFFFFF"

        figure.add_trace(go.Scatter(
            x=status_rows["place"], y=status_rows["category"], mode="markers+text", text=marks,
            textfont={"color": text_color, "size": 15}, name=style.status_words(status) + " (" + str(len(status_rows))
            + ")", customdata=status_rows["skill_id"], hovertext=hover_texts, hoverinfo="text", showlegend=True,
            marker={"symbol": "square", "size": 22, "color": STATUS_COLORS[status],
                    "line": {"width": 1.5, "color": STATUS_LINES[status]}}))

    category_names = list(dict.fromkeys(map_table["category"]))
    figure.update_xaxes(visible=False, range=[0.4, map_table["place"].max() + 0.6], fixedrange=True)
    figure.update_yaxes(showgrid=False, categoryorder="array", categoryarray=category_names[::-1], fixedrange=True,
                        tickfont={"color": INK})

    return apply_the_look(figure, 60 + 34 * len(category_names))


def make_week_chart(week_table):
    # Two panels with the same weeks, never two scales in one: above the accuracy, below the number of answers.
    # A week with fewer than 10 answers is a grey point.
    figure = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.68, 0.32], vertical_spacing=0.08)

    for kind, (color, symbol) in KIND_STYLES.items():
        kind_rows = week_table[week_table["kind"] == kind]

        if kind_rows["answers"].sum() == 0:
            continue

        point_colors = []
        bar_colors = []
        hover_texts = []

        for week_row in kind_rows.to_dict("records"):
            point_colors.append(color if week_row["enough"] else NOT_ENOUGH)
            bar_colors.append(color if week_row["enough"] else NOT_ENOUGH)
            hover_texts.append(make_week_hover_text(week_row))

        weeks = make_week_labels(kind_rows)
        figure.add_trace(go.Scatter(x=weeks, y=kind_rows["accuracy"], mode="lines+markers", name=kind.capitalize(),
                                    line={"color": color, "width": 2}, hovertext=hover_texts, hoverinfo="text",
                                    connectgaps=True, marker={"size": 10, "symbol": symbol, "color": point_colors,
                                                              "line": {"width": 2, "color": PAPER}}), row=1, col=1)
        figure.add_trace(go.Bar(x=weeks, y=kind_rows["answers"], marker={"color": bar_colors}, showlegend=False,
                                hovertext=hover_texts, hoverinfo="text", name=kind.capitalize()), row=2, col=1)

    figure.update_yaxes(range=[-0.05, 1.08], tickvals=[0, 0.5, 1], tickformat=".0%", row=1, col=1)
    figure.update_yaxes(title={"text": "answers", "font": {"size": 12, "color": SMALL_TEXT}}, rangemode="tozero",
                        nticks=4, row=2, col=1)
    figure.update_xaxes(showgrid=False, type="category")
    figure.update_layout(bargap=0.6, bargroupgap=0.1, showlegend=True)

    return apply_the_look(figure, 360)


def make_week_labels(kind_rows):
    week_labels = []

    for week in kind_rows["week"]:
        week_labels.append(make_week_label(week))

    return week_labels


def make_week_label(week):
    return str(week.day) + " " + week.strftime("%b")


def make_week_hover_text(week_row):
    week_text = "Week of " + make_week_label(week_row["week"]) + ", " + week_row["kind"] + "<br>"

    if week_row["answers"] == 0:
        return week_text + "no answers"

    week_text = week_text + make_percent(week_row["accuracy"]) + " right, " + count_answers_text(week_row["answers"])

    if not week_row["enough"]:
        week_text = week_text + " (" + NOT_ENOUGH_TEXT + ")"

    return week_text


# ---------- before and after a lesson (2026-12-20) ----------

def make_lesson_row_label(lesson_row):
    counts_text = str(lesson_row["before_answers"]) + " before · " + str(lesson_row["after_answers"]) + " after"

    return lesson_row["name"] + "<br><span style='font-size:12px'>" + counts_text + "</span>"


def has_accuracy(accuracy):
    # The table holds NaN (not None) for a side with no answers.
    return accuracy is not None and not pd.isna(accuracy)


def make_lesson_chart(lesson_table):
    # Two dots per skill: before the lesson (an outline) and after it (filled), joined by a line. Grey, with
    # "not enough data yet", when one side has fewer than 5 answers. Numbers always beside the dots.
    figure = go.Figure()
    before_dots = {"x": [], "y": [], "text": [], "color": []}
    after_dots = {"x": [], "y": [], "text": [], "color": []}

    for lesson_row in lesson_table.to_dict("records"):
        label = make_lesson_row_label(lesson_row)
        dot_color = DARK_BLUE

        if not lesson_row["enough"]:
            dot_color = NOT_ENOUGH

        before_accuracy = lesson_row["before_accuracy"]
        after_accuracy = lesson_row["after_accuracy"]

        if has_accuracy(before_accuracy) and has_accuracy(after_accuracy):
            figure.add_trace(go.Scatter(x=[before_accuracy, after_accuracy], y=[label, label], mode="lines",
                                        line={"color": GRID, "width": 4}, hoverinfo="skip", showlegend=False))

        if has_accuracy(before_accuracy):
            before_dots["x"].append(before_accuracy)
            before_dots["y"].append(label)
            before_dots["text"].append(make_percent(before_accuracy))
            before_dots["color"].append(dot_color)

        if has_accuracy(after_accuracy):
            after_text = make_percent(after_accuracy)

            if not lesson_row["enough"]:
                after_text = after_text + " · " + NOT_ENOUGH_TEXT

            after_dots["x"].append(after_accuracy)
            after_dots["y"].append(label)
            after_dots["text"].append(after_text)
            after_dots["color"].append(dot_color)

    before_marker = {"size": 14, "color": PAPER, "line": {"color": before_dots["color"], "width": 2}}
    figure.add_trace(go.Scatter(x=before_dots["x"], y=before_dots["y"], mode="markers+text", name="before the lesson",
                                text=before_dots["text"], textposition="top center", hoverinfo="text",
                                marker=before_marker))
    figure.add_trace(go.Scatter(x=after_dots["x"], y=after_dots["y"], mode="markers+text", name="after the lesson",
                                text=after_dots["text"], textposition="bottom center", hoverinfo="text",
                                marker={"size": 14, "color": after_dots["color"]}))
    figure.update_xaxes(range=[-0.05, 1.1], tickvals=[0, 0.25, 0.5, 0.75, 1], tickformat=".0%")
    figure.update_yaxes(autorange="reversed", showgrid=False, tickfont={"color": INK})

    return apply_the_look(figure, 120 + 70 * len(lesson_table))


# ---------- seconds per answer by skill (2026-12-20) ----------

def make_speed_chart(speed_table):
    # One bar per skill, the slowest on top. Grey with "not enough data yet" under 5 answers.
    labels = []
    lengths = []
    colors = []
    texts = []

    for speed_row in speed_table.to_dict("records"):
        labels.append(speed_row["name"] + " · " + count_answers_text(speed_row["answers"]))
        lengths.append(speed_row["median_seconds"])
        seconds_text = str(round(speed_row["median_seconds"])) + " s"

        if speed_row["enough"]:
            colors.append(DARK_BLUE)
            texts.append(seconds_text)
        else:
            colors.append(NOT_ENOUGH)
            texts.append(seconds_text + " · " + NOT_ENOUGH_TEXT)

    figure = go.Figure(go.Bar(x=lengths, y=labels, orientation="h", marker={"color": colors}, text=texts, width=0.45,
                              textposition="outside", textfont={"color": INK}, cliponaxis=False, hoverinfo="text",
                              hovertext=texts))
    longest_bar = max(lengths, default=10)
    figure.update_xaxes(range=[0, longest_bar * 1.5], ticksuffix=" s")
    figure.update_yaxes(autorange="reversed", showgrid=False, tickfont={"color": INK})

    return apply_the_look(figure, 120 + 45 * len(speed_table))


# ---------- AI requests per day (2026-12-20) ----------

def make_request_chart(request_table, stop_at):
    # One bar per day, and a dashed line where the app stops. A day near the stop point keeps its colour: the number
    # beside the line says it.
    figure = go.Figure(go.Bar(x=request_table["day"], y=request_table["requests"], marker={"color": MIDDLE_BLUE},
                              hovertemplate="%{x|%d %b}: %{y} requests<extra></extra>"))
    figure.add_hline(y=stop_at, line={"color": INK, "dash": "dash", "width": 1},
                     annotation_text="the app stops at " + str(stop_at), annotation_position="top left",
                     annotation_font={"color": SMALL_TEXT})
    highest = max(int(request_table["requests"].max()), stop_at)
    figure.update_yaxes(range=[0, highest * 1.15])
    figure.update_xaxes(showgrid=False, tickformat="%d %b")

    return apply_the_look(figure, 260)


# ---------- grader agreement per prompt version (2026-12-20) ----------

GRADER_MARKERS = {"holdout": "diamond"}


def make_grader_chart(agreement_table):
    # One line per grader over time: each dot is a complete run, the prompt version in the hover. Unseen (holdout)
    # runs are diamonds, never joined to the line: they were graded once. A dashed line at the 90% target.
    figure = go.Figure()
    line_colors = [DARK_BLUE, MIDDLE_BLUE, SMALL_TEXT, INK, LIGHT_BLUE, NOT_ENOUGH]

    for color_number, grader in enumerate(agreement_table["grader"].unique()):
        grader_runs = agreement_table[agreement_table["grader"] == grader]
        color = line_colors[color_number % len(line_colors)]

        for split_name, split_runs in grader_runs.groupby("split"):
            hover_texts = []

            for run in split_runs.to_dict("records"):
                hover_texts.append(grader + " · " + run["prompt_version"] + " · " + split_name + " · "
                                   + make_percent(run["agreement"]) + " of " + str(run["rows"]))

            is_unseen = split_name == "holdout"
            mode = "lines+markers"
            name = grader

            if is_unseen:
                mode = "markers"
                name = grader + " (unseen)"

            figure.add_trace(go.Scatter(x=split_runs["date"], y=split_runs["agreement"], mode=mode, name=name,
                                        line={"color": color}, hovertext=hover_texts, hoverinfo="text",
                                        marker={"size": 10, "color": color,
                                                "symbol": GRADER_MARKERS.get(split_name, "circle")}))

    figure.add_hline(y=stats.GRADER_TARGET, line={"color": INK, "dash": "dash", "width": 1},
                     annotation_text="target 90%", annotation_position="bottom left",
                     annotation_font={"color": SMALL_TEXT})
    figure.update_yaxes(range=[0.5, 1.05], tickformat=".0%")
    figure.update_xaxes(showgrid=False, tickformat="%d %b")

    return apply_the_look(figure, 320)
