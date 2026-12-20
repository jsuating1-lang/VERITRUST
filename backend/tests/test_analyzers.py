from app.services.url_analyzer import analyze_url
from app.services.sms_analyzer import analyze_sms


def test_https_domain_is_safe():
    result = analyze_url("https://example.com")
    assert result.trust_score >= 75


def test_suspicious_url_is_high_risk():
    result = analyze_url("http://secure-login.example.xyz/verify/otp")
    assert result.trust_score < 75


def test_otp_sms_is_risky():
    result = analyze_sms("URGENT: verify your OTP immediately or your account will be suspended")
    assert result.trust_score < 75


def test_empty_sms_is_high_risk():
    result = analyze_sms("   ")
    assert result.trust_score == 0
