from app.services.leads import LeadData, decide_next_action


def test_incomplete_lead_asks_for_first_missing_field():
    lead = LeadData(service="renovare completă", location="Chișinău")
    action, field = decide_next_action(lead)
    assert action == "ask"
    assert field == "property_type"


def test_complete_lead_triggers_completion():
    lead = LeadData(
        service="renovare completă",
        location="Chișinău",
        property_type="apartment",
        area_m2=70,
        name="Ana",
        phone="+37360000000",
    )
    action, field = decide_next_action(lead)
    assert action == "complete"
    assert field is None


def test_merge_keeps_known_values_when_new_message_is_silent_on_them():
    lead = LeadData(service="renovare completă", location="Chișinău")
    merged = lead.merge({"service": None, "location": None, "name": "Ana"})
    assert merged.service == "renovare completă"
    assert merged.location == "Chișinău"
    assert merged.name == "Ana"


def test_merge_overwrites_with_new_non_null_values():
    lead = LeadData(area_m2=50)
    merged = lead.merge({"area_m2": 70})
    assert merged.area_m2 == 70
