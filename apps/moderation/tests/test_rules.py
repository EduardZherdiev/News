from apps.moderation.rules import normalize_text
def test_normalize_text(): assert normalize_text("  ПРИВІТ   !!!!! ")=="привіт !!"
