
# تخزين جلسات المحادثات مؤقتًا
sessions = {}


# مراحل المكالمة بالترتيب
CONVERSATION_STAGES = [
    "welcome",
    "location",
    "finishing",
    "area",
    "bedrooms",
    "bathrooms",
    "floor_type",
    "payment",
    "property_search",
    "property_presentation",
    "visit",
    "ended"
]


# إنشاء جلسة جديدة للعميل
def create_session(session_id):
    session = {
        # الشروط الأساسية القديمة
        "base_filters": {
            "city": None,
            "min_price": None,
            "max_price": None,
            "min_area": None,
            "max_area": None
        },

        # اختيارات العميل أثناء المكالمة
        "customer_choices": {
            "location": None,
            "finishing": None,
            "min_area": None,
            "max_area": None,
            "bedrooms": None,
            "bathrooms": None,
            "floor_type": None,
            "payment_method": None
        },

        # الصفات الإضافية
        "extra_filters": {},

        # الصفات التي تراجع عنها العميل
        "removed_attributes": [],

        # الشقق المطابقة لآخر بحث
        "matched_properties": [],

        # الشقق التي سمع العميل تفاصيلها
        "heard_property_ids": [],

        # إعدادات عرض النتائج
        "display_settings": {
            "mode": "two_by_two",
            "requested_count": 2,
            "waiting_for_continue": False,
            "presentation_finished": False
        },

        # مرحلة المحادثة الحالية
        "conversation_stage": "welcome"
    }

    sessions[session_id] = session

    return session


# استرجاع جلسة العميل
def get_session(session_id):
    return sessions.get(session_id)


# الانتقال إلى مرحلة جديدة
def set_conversation_stage(session_id, stage):
    session = get_session(session_id)

    if session is None or stage not in CONVERSATION_STAGES:
        return False

    session["conversation_stage"] = stage

    return True


# حفظ إجابة العميل
def update_customer_choice(session_id, attribute, value):
    session = get_session(session_id)

    if session is None:
        return False

    if attribute not in session["customer_choices"]:
        return False

    session["customer_choices"][attribute] = value

    return True


# إضافة صفة جديدة أو تعديل صفة موجودة
def add_attribute(session_id, attribute, value):
    session = get_session(session_id)

    if session is None:
        return False

    session["extra_filters"][attribute] = value

    if attribute in session["removed_attributes"]:
        session["removed_attributes"].remove(attribute)

    return True


# التراجع عن صفة إضافية
def remove_attribute(session_id, attribute):
    session = get_session(session_id)

    if session is None:
        return False

    if attribute not in session["extra_filters"]:
        return False

    del session["extra_filters"][attribute]

    if attribute not in session["removed_attributes"]:
        session["removed_attributes"].append(attribute)

    return True


# حفظ نتائج البحث الجديدة
def set_search_results(session_id, new_results):
    session = get_session(session_id)

    if session is None:
        return False

    old_ids = [
        p["id"] for p in session["matched_properties"]
    ]

    new_ids = [
        p["id"] for p in new_results
    ]

    if old_ids != new_ids:
        session["heard_property_ids"] = []
        session["display_settings"]["waiting_for_continue"] = False
        session["display_settings"]["presentation_finished"] = False

    session["matched_properties"] = new_results

    return True


# تسجيل الشقة التي سمع العميل تفاصيلها
def mark_property_as_heard(session_id, property_id):
    session = get_session(session_id)

    if session is None:
        return False

    if property_id not in session["heard_property_ids"]:
        session["heard_property_ids"].append(property_id)

    return True


# اختيار الشقق التي لم يسمعها العميل
def show_properties(session_id, count=2):
    session = get_session(session_id)

    if session is None or count <= 0:
        return []

    unheard_properties = [
        property
        for property in session["matched_properties"]
        if property["id"] not in session["heard_property_ids"]
    ]

    return unheard_properties[:count]


# معرفة هل توجد شقق لم يسمعها العميل
def has_more_properties(session_id):
    session = get_session(session_id)

    if session is None:
        return False

    return len(show_properties(session_id, count=1)) > 0


# تسجيل أن العميل ينتظر سؤاله عن عرض المزيد
def set_waiting_for_continue(session_id, waiting):
    session = get_session(session_id)

    if session is None:
        return False

    session["display_settings"]["waiting_for_continue"] = waiting

    return True


# إنهاء عرض الشقق
def finish_property_presentation(session_id):
    session = get_session(session_id)

    if session is None:
        return False

    session["display_settings"]["presentation_finished"] = True
    session["display_settings"]["waiting_for_continue"] = False

    return True


# حفظ الشروط الأساسية للعميل
def set_base_filters(
    session_id,
    city,
    min_price,
    max_price,
    min_area,
    max_area
):
    session = get_session(session_id)

    if session is None:
        return False

    session["base_filters"] = {
        "city": city,
        "min_price": min_price,
        "max_price": max_price,
        "min_area": min_area,
        "max_area": max_area
    }

    return True
