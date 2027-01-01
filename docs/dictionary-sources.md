# Dictionary Sources — مصادر المصطلحات لوحدة glossary

**التاريخ:** 2027-01-02 · **العلاقة المعمارية:** translation-core لا يستورد القواميس مباشرة؛ وحدة `translation_core.glossary` (فرض المصطلحات) تستهلك مصطلحات معتمدة قادمة من glossary-api.

## خط المصطلحات المعتمد في المنظومة

```
GoldenDict dictionary (StarDict/MDX/DSL)
        │  pyglossary (أداة CLI خارجية — GPL، لا تبعية)
        ▼
glossary-api  /api/merge  (CSV: english, arabic, definition_*, source…)
        │  مراجعة معتمدة في واجهة glossary-api
        ▼
مصطلحات معتمدة (JSON/CSV export)
        │
        ▼
translation_core.glossary — فرض المصطلح في الترجمة + كشف الأشكال الممنوعة
```

## القواعد

1. لا قاموس يدخل المنظومة بدون إسناد provenance — السجل المركزي:
   `omni-medical-dictionaries/docs/DICTIONARY_SOURCES.md`.
2. مصطلح بلا مصدر/رخصة = مرفوض من الفرض التلقائي (بلا تحرير صامت — نفس مبدأ الوحدة).
3. القواميس التجارية: استخدام محلي شخصي فقط.

## مراجع المنظومة (2027-01-02)

- قناة GoldenDict الرسمية: t.me/goldendict (حزم التطبيق + واجهة عربية)
- مجموعة النقاش: t.me/goldendict_chat
- استقطاعات عربية: t.me/goldendictionaryCollections
- Al-Mawrid بصيغة GoldenDict: github.com/0xdolan/Al-Mawrid
- المحول المعياري: github.com/pyglossary/pyglossary (GPL — أداة خارجية)
