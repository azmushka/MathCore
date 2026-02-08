import json
from typing import Dict

from django.http import HttpRequest, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from . import generator


LEVELS_INFO: Dict[int, Dict[str, str]] = {
    1: {"title": "Уровень 1", "subtitle": "Сложение и вычитание до 10"},
    2: {"title": "Уровень 2", "subtitle": "Двузначные числа до 100"},
    3: {"title": "Уровень 3", "subtitle": "Табличное умножение и деление"},
    4: {"title": "Уровень 4", "subtitle": "Комбинированные выражения"},
}


@require_GET
def index(request: HttpRequest) -> HttpResponse:
    raw_best = request.session.get("best_results", {})
    best = {int(k): v for k, v in raw_best.items()}
    levels_data = [
        {"num": num, "info": info, "best": best.get(num)}
        for num, info in LEVELS_INFO.items()
    ]
    return render(
        request,
        "trainer/index.html",
        {"levels_data": levels_data},
    )


@require_GET
def level_detail(request: HttpRequest, level: int) -> HttpResponse:
    info = LEVELS_INFO.get(level)
    if not info:
        return redirect("index")
    return render(request, "trainer/level.html", {"level": level, "info": info})


@require_GET
def train(request: HttpRequest, level: int) -> HttpResponse:
    info = LEVELS_INFO.get(level)
    if not info:
        return redirect("index")

    task_count = 10
    tasks = generator.generate_set(level, task_count)
    return render(
        request,
        "trainer/train.html",
        {
            "level": level,
            "info": info,
            "tasks": tasks,
            "task_count": task_count,
        },
    )


@require_http_methods(["GET", "POST"])
def result(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        payload = request.POST.get("result_payload")
        if not payload:
            return HttpResponseBadRequest("Нет данных результата")
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            return HttpResponseBadRequest("Некорректный формат данных")

        request.session["last_result"] = data

        # Обновляем лучший результат по точности
        level = str(data.get("level"))
        best_results = request.session.get("best_results", {})
        current_best = best_results.get(level)
        if not current_best or data.get("accuracy", 0) > current_best.get("accuracy", 0):
            best_results[level] = {
                "accuracy": data.get("accuracy", 0),
                "correct": data.get("correct", 0),
                "total": data.get("total", 0),
                "time": data.get("total_time", 0),
            }
            request.session["best_results"] = best_results

        return redirect("result")

    result_data = request.session.get("last_result")
    if not result_data:
        return redirect("index")

    level_info = LEVELS_INFO.get(result_data.get("level"))
    return render(
        request,
        "trainer/result.html",
        {"result": result_data, "level_info": level_info},
    )
