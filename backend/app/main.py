
from fastapi import FastAPI, HTTPException, Query

from app.properties import get_all_properties

from app.conversation_state import (
    create_session,
    get_session,
    set_base_filters,
    set_search_results,
    show_properties,
    mark_property_as_heard
)


app = FastAPI(
    title="AI Real Estate Call Center",
    description="AI-powered call center for real estate companies",
    version="1.0.0"
)


# البحث عن العقارات من قاعدة البيانات
def find_properties(
    city=None,
    min_price=None,
    max_price=None,
    min_area=None,
    max_area=None,
    bedrooms=None,
    finishing=None,
    available_only=False
):

    all_properties = get_all_properties()

    results = []

    for property in all_properties:

        # استبعاد العقارات التي لا تحتوي على بيانات أساسية
        if (
            property["price"] is None
            or property["area"] is None
            or property["city"] is None
        ):
            continue

        # البحث داخل الموقع
        if city is not None:
            if city.lower() not in property["city"].lower():
                continue

        # فلترة السعر
        if min_price is not None and property["price"] < min_price:
            continue

        if max_price is not None and property["price"] > max_price:
            continue

        # فلترة المساحة
        if min_area is not None and property["area"] < min_area:
            continue

        if max_area is not None and property["area"] > max_area:
            continue

        # فلترة عدد غرف النوم
        if bedrooms is not None and property["bedrooms"] != bedrooms:
            continue

        # فلترة التشطيب
        if finishing is not None and property["finishing"] != finishing:
            continue

        # فلترة حالة الإتاحة
        if available_only and property["available"] is not True:
            continue

        results.append(property)

    # ترتيب النتائج حسب السعر من الأقل للأعلى
    results.sort(key=lambda p: p["price"])

    return results


# الصفحة الرئيسية
@app.get("/")
def home():

    return {
        "message": "Welcome to AI Real Estate Call Center!",
        "status": "Running successfully"
    }


# عرض جميع العقارات
@app.get("/properties")
def get_properties(
    limit: int = Query(default=50, ge=1, le=1000),
    offset: int = Query(default=0, ge=0)
):

    return get_all_properties(
        limit=limit,
        offset=offset
    )

# إنشاء جلسة جديدة للعميل
@app.post("/sessions/{session_id}")
def start_session(session_id: str):

    existing_session = get_session(session_id)

    if existing_session is not None:
        return {
            "message": "الجلسة موجودة بالفعل",
            "session": existing_session
        }

    session = create_session(session_id)

    return {
        "message": "تم إنشاء الجلسة بنجاح",
        "session": session
    }


# حفظ الشروط الأساسية للعميل
@app.put("/sessions/{session_id}/filters")
def update_base_filters(
    session_id: str,
    city: str,
    min_price: int,
    max_price: int,
    min_area: int,
    max_area: int
):

    session = get_session(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="الجلسة غير موجودة"
        )

    if min_price < 0 or max_price < 0:
        raise HTTPException(
            status_code=400,
            detail="السعر لا يمكن أن يكون سالبًا"
        )

    if min_area <= 0 or max_area <= 0:
        raise HTTPException(
            status_code=400,
            detail="المساحة يجب أن تكون أكبر من صفر"
        )

    if min_price > max_price:
        raise HTTPException(
            status_code=400,
            detail="الحد الأدنى للسعر أكبر من الحد الأقصى"
        )

    if min_area > max_area:
        raise HTTPException(
            status_code=400,
            detail="الحد الأدنى للمساحة أكبر من الحد الأقصى"
        )

    set_base_filters(
        session_id,
        city,
        min_price,
        max_price,
        min_area,
        max_area
    )

    return {
        "message": "تم حفظ الشروط الأساسية بنجاح",
        "base_filters": session["base_filters"]
    }


# البحث باستخدام الشروط المحفوظة في جلسة العميل
@app.post("/sessions/{session_id}/search")
def search_session_properties(session_id: str):

    session = get_session(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="الجلسة غير موجودة"
        )

    base = session["base_filters"]
    extra = session["extra_filters"]

    if any(value is None for value in base.values()):
        raise HTTPException(
            status_code=400,
            detail="يجب إدخال الشروط الأساسية أولاً"
        )

    results = find_properties(
        city=base["city"],
        min_price=base["min_price"],
        max_price=base["max_price"],
        min_area=base["min_area"],
        max_area=base["max_area"],
        bedrooms=extra.get("bedrooms"),
        finishing=extra.get("finishing"),
        available_only=True
    )

    set_search_results(session_id, results)

    return {
        "message": "تم البحث بنجاح",
        "total_results": len(results)
    }


# البحث عن العقارات حسب المدينة أو الموقع
@app.get("/properties/search")
def search_properties(city: str):

    return find_properties(city=city)


# البحث حسب الحد الأقصى للسعر
@app.get("/properties/filter")
def filter_properties(max_price: int):

    return find_properties(
        max_price=max_price,
        available_only=True
    )


# البحث المتقدم
@app.get("/properties/advanced-search")
def advanced_search(
    city: str,
    min_price: int,
    max_price: int,
    min_area: int,
    max_area: int,
    bedrooms: int | None = None,
    finishing: str | None = None,
    offset: int = Query(default=0, ge=0)
):

    if min_price < 0 or max_price < 0:
        raise HTTPException(
            status_code=400,
            detail="السعر لا يمكن أن يكون سالبًا"
        )

    if min_area <= 0 or max_area <= 0:
        raise HTTPException(
            status_code=400,
            detail="المساحة يجب أن تكون أكبر من صفر"
        )

    if min_price > max_price or min_area > max_area:
        raise HTTPException(
            status_code=400,
            detail="الحد الأدنى لا يمكن أن يكون أكبر من الحد الأقصى"
        )

    results = find_properties(
        city=city,
        min_price=min_price,
        max_price=max_price,
        min_area=min_area,
        max_area=max_area,
        bedrooms=bedrooms,
        finishing=finishing,
        available_only=True
    )

    total_results = len(results)

    displayed_results = results[offset:offset + 3]

    return {
        "total_results": total_results,
        "displayed_count": len(displayed_results),
        "has_more": offset + 3 < total_results,
        "next_offset": (
            offset + 3 if offset + 3 < total_results else None
        ),
        "properties": displayed_results
    }


# عرض العقارات التي لم يسمعها العميل
@app.get("/sessions/{session_id}/show")
def show_session_properties(
    session_id: str,
    count: int = Query(default=2, gt=0, le=100)
):

    session = get_session(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="الجلسة غير موجودة"
        )

    properties_to_show = show_properties(session_id, count)

    if not properties_to_show:
        return {
            "message": "لا توجد شقق أخرى لعرضها",
            "properties": [],
            "remaining_results": 0
        }

    remaining_results = len([
        p for p in session["matched_properties"]
        if p["id"] not in session["heard_property_ids"]
    ])

    return {
        "message": "تم جلب الشقق بنجاح",
        "properties": properties_to_show,
        "remaining_results": remaining_results
    }


# تسجيل الشقة بعد انتهاء العميل من سماع تفاصيلها
@app.post("/sessions/{session_id}/heard/{property_id}")
def mark_property_heard(session_id: str, property_id: int):

    session = get_session(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="الجلسة غير موجودة"
        )

    matched_ids = [
        p["id"] for p in session["matched_properties"]
    ]

    if property_id not in matched_ids:
        raise HTTPException(
            status_code=400,
            detail="الشقة ليست ضمن نتائج بحث العميل"
        )

    success = mark_property_as_heard(session_id, property_id)

    if not success:
        raise HTTPException(
            status_code=400,
            detail="تعذر تسجيل الشقة"
        )

    return {
        "message": "تم تسجيل الشقة كمسموعة بنجاح",
        "heard_property_ids": session["heard_property_ids"]
    }




