
from app.conversation_state import (
    create_session,
    get_session,
    add_attribute,
    remove_attribute
)

# إنشاء جلسة للعميل
create_session("customer_001")

# إضافة شرط التشطيب الكامل
add_attribute(
    "customer_001",
    "finishing",
    "تشطيب كامل"
)

print("بعد إضافة الصفة:")
print(get_session("customer_001")["extra_filters"])


# التراجع عن شرط التشطيب
remove_attribute("customer_001", "finishing")

print("\nبعد التراجع عن الصفة:")
print(get_session("customer_001")["extra_filters"])

print("الصفات المتراجع عنها:")
print(get_session("customer_001")["removed_attributes"])


# إضافة الشرط مرة أخرى
add_attribute(
    "customer_001",
    "finishing",
    "تشطيب كامل"
)

print("\nبعد إضافة الصفة مرة أخرى:")
print(get_session("customer_001")["extra_filters"])

print("الصفات المتراجع عنها:")
print(get_session("customer_001")["removed_attributes"])




from app.conversation_state import (
    set_search_results,
    show_properties,
    mark_property_as_heard
)

# إنشاء نتائج تجريبية
test_properties = [
    {"id": 1, "title": "شقة رقم 1"},
    {"id": 2, "title": "شقة رقم 2"},
    {"id": 3, "title": "شقة رقم 3"},
    {"id": 4, "title": "شقة رقم 4"}
]

# حفظ نتائج البحث
set_search_results("customer_001", test_properties)

# عرض أول شقتين
print("\nأول شقتين:")
print(show_properties("customer_001"))

# تسجيل سماع الشقة الأولى
mark_property_as_heard("customer_001", 1)

# عرض الشقق التالية غير المسموعة
print("\nبعد سماع الشقة الأولى:")
print(show_properties("customer_001"))



# تسجيل سماع الشقة رقم 2
mark_property_as_heard("customer_001", 2)

# عرض حالة الشقق التي سمعها العميل
print("\nالشقق التي سمعها العميل:")
print(get_session("customer_001")["heard_property_ids"])

# البحث مرة أخرى بنفس النتائج
set_search_results("customer_001", test_properties)

print("\nبعد إعادة البحث بنفس النتائج:")
print(get_session("customer_001")["heard_property_ids"])

# تغيير ترتيب النتائج
new_test_properties = [
    {"id": 3, "title": "شقة رقم 3"},
    {"id": 2, "title": "شقة رقم 2"},
    {"id": 1, "title": "شقة رقم 1"},
    {"id": 4, "title": "شقة رقم 4"}
]

set_search_results("customer_001", new_test_properties)

print("\nبعد تغيير ترتيب النتائج:")
print(get_session("customer_001")["heard_property_ids"])