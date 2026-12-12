
from app.conversation_state import get_session


def get_stage_message(session_id, available_options=None):
    """
    إرجاع الرسالة المناسبة حسب مرحلة المكالمة الحالية.
    available_options ستُستخدم لاحقًا لعرض الاختيارات المتاحة من قاعدة البيانات.
    """

    session = get_session(session_id)

    if session is None:
        return "عذرًا، لم يتم العثور على جلسة المحادثة."

    stage = session["conversation_stage"]

    messages = {
        "welcome": (
            "أهلاً بحضرتك، معاك المساعد العقاري. "
            "هنساعدك تلاقي الشقة المناسبة ليك. "
            "ممكن أعرف حضرتك بتدور على شقة في منطقة إيه؟"
        ),

        "location": (
            "ممكن تحدد المنطقة اللي حابب تشتري فيها الشقة؟"
        ),

        "finishing": (
            "تحب الشقة تكون بتشطيب إيه؟"
        ),

        "area": (
            "تحب مساحة الشقة تكون في حدود كام متر؟ "
            "ممكن تحدد أقل وأكبر مساحة مناسبة ليك."
        ),

        "bedrooms": (
            "تحب الشقة يكون فيها كام غرفة نوم؟"
        ),

        "bathrooms": (
            "تحب الشقة يكون فيها كام حمام؟"
        ),

        "floor_type": (
            "تفضل الشقة تكون في الدور الأرضي، "
            "ولا الأخير، ولا دور متكرر؟"
        ),

        "payment": (
            "تحب تشتري الشقة كاش ولا بالتقسيط؟"
        ),

        "property_search": (
            "تمام، هبحث لحضرتك عن الشقق المناسبة لطلبك."
        ),

        "property_presentation": (
            "دي بعض الشقق المناسبة لطلبك. "
            "تحب أكمّل وأعرض عليك شقق تانية؟"
        ),

        "visit": (
            "تحب نحدد لحضرتك موعد لمعاينة الشقة؟"
        ),

        "ended": (
            "شكرًا لاتصال حضرتك، نتمنى نكون قدرنا نساعدك."
        )
    }

    message = messages.get(stage)

    if message is None:
        return "عذرًا، حصلت مشكلة في تحديد مرحلة المحادثة."

    # إضافة الاختيارات المتاحة عندما تكون موجودة
    if available_options:
        options_text = "، ".join(str(option) for option in available_options)
        message += f" الاختيارات المتاحة هي: {options_text}."

    return message
