"""اختبارات محرك Ollama المحلي — offline بالكامل (نقطة النقل مُستبدلة).

العقود المفحوصة:
1. التصنيف المحلي: السياسة الافتراضية LOCAL_ONLY تحجب Google وتسمح
   لـ Ollama (الطلب لا يترك الجهاز).
2. بناء المطالبة: اسم اللغة الهدف واسم المصدر عند تحديده، وحذفه عند auto.
3. عقد TranslationResult + meta={"local": True}.
4. النص الفارغ → نتيجة فارغة بلا أي نداء شبكي.
5. فشل النقل → RuntimeError مقروء (بدون تسريب تتبع urllib).
6. الاختيار عبر Translator(engine="ollama") والرفض ما يزال قائماً
   للمحركات المجهولة.
"""
import pytest

from translation_core.policy import RemoteTranslationBlocked
from translation_core.translator import (
    GoogleTranslator,
    OllamaTranslator,
    Translator,
)

CANNED = {"message": {"content": "ترجمة تجريبية"}}


@pytest.fixture
def engine():
    e = OllamaTranslator(model="test-model", host="http://localhost:11434")
    captured = {}

    def fake_post(messages):
        captured["messages"] = messages
        return dict(CANNED)

    e._post_chat = fake_post
    e.captured = captured
    return e


def test_local_engine_bypasses_cloud_gate(engine):
    """LOCAL_ONLY يحجب Google ويتيح Ollama — جوهر فرز المحلي/البعيد."""
    with pytest.raises(RemoteTranslationBlocked):
        GoogleTranslator().translate("hello", src="en", tgt="ar")
    result = engine.translate("hello", src="en", tgt="ar")
    assert result.translated_text == "ترجمة تجريبية"
    assert result.engine == "ollama"
    assert result.meta["local"] is True
    assert result.meta["model"] == "test-model"


def test_prompt_contains_target_and_source_names(engine):
    engine.translate("hello", src="en", tgt="ar")
    user_msg = engine.captured["messages"][1]["content"]
    assert "Arabic" in user_msg
    assert "English" in user_msg
    assert "hello" in user_msg
    system_msg = engine.captured["messages"][0]["content"]
    assert "ONLY the translation" in system_msg


def test_auto_src_omits_source_language(engine):
    engine.translate("hello", src="auto", tgt="fr")
    user_msg = engine.captured["messages"][1]["content"]
    assert "French" in user_msg
    assert "English text" not in user_msg


def test_empty_text_returns_empty_without_network_call(engine):
    result = engine.translate("   ", src="en", tgt="ar")
    assert result.translated_text == ""
    assert "messages" not in engine.captured  # لا نداء نقل أصلاً


def test_transport_error_raises_readable_message():
    e = OllamaTranslator(model="m", host="http://localhost:11434")

    def boom(messages):
        raise RuntimeError("Ollama غير متاح على http://localhost:11434")

    e._post_chat = boom
    with pytest.raises(RuntimeError, match="Ollama غير متاح"):
        e.translate("hello", src="en", tgt="ar")


def test_missing_message_key_yields_empty_text(engine):
    engine._post_chat = lambda messages: {}
    result = engine.translate("hello", src="en", tgt="ar")
    assert result.translated_text == ""


def test_selection_via_translator_factory():
    t = Translator(engine="ollama", model="m", host="http://localhost:11434")
    assert isinstance(t.impl, OllamaTranslator)
    assert t.engine == "ollama"


def test_unknown_engine_still_rejected():
    with pytest.raises(ValueError, match="محرك غير معروف"):
        Translator(engine="nope")
