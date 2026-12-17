from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET

from .models import ETLEvent


def analytics():
    totals = ETLEvent.objects.aggregate(
        events=Count("event_id"),
        sales_cents=Sum("amount_cents", filter=Q(kind="sale"), default=0),
        refunds_cents=Sum("amount_cents", filter=Q(kind="refund"), default=0),
    )
    totals["net_cents"] = totals["sales_cents"] - totals["refunds_cents"]
    daily = list(
        ETLEvent.objects.values("day")
        .annotate(
            sales_cents=Sum("amount_cents", filter=Q(kind="sale"), default=0),
            refunds_cents=Sum("amount_cents", filter=Q(kind="refund"), default=0),
        )
        .order_by("day")
    )
    stores = list(
        ETLEvent.objects.values("store")
        .annotate(
            sales_cents=Sum("amount_cents", filter=Q(kind="sale"), default=0),
            refunds_cents=Sum("amount_cents", filter=Q(kind="refund"), default=0),
        )
        .order_by("store")
    )
    for r in daily + stores:
        r["net_cents"] = r["sales_cents"] - r["refunds_cents"]
    return {**totals, "daily": daily, "stores": stores}


@require_GET
def api_summary(request):
    return JsonResponse(analytics())


@require_GET
def home(request):
    stats = analytics()

    def brl(value):
        return f"R$ {value / 100:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")

    maximum = max((r["sales_cents"] for r in stats["daily"]), default=1) or 1
    daily = [
        {**r, "percent": round(r["sales_cents"] * 100 / maximum), "sales": brl(r["sales_cents"])}
        for r in stats["daily"]
    ]
    stores = [
        {
            **r,
            "sales": brl(r["sales_cents"]),
            "refunds": brl(r["refunds_cents"]),
            "net": brl(r["net_cents"]),
        }
        for r in stats["stores"]
    ]
    return render(
        request,
        "retail_dashboard/home.html",
        {
            "stats": stats,
            "daily": daily,
            "stores": stores,
            "sales": brl(stats["sales_cents"]),
            "refunds": brl(stats["refunds_cents"]),
            "net": brl(stats["net_cents"]),
        },
    )
