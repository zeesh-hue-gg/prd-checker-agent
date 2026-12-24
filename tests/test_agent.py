from app.agent import deterministic_scan

def test_detects_missing_out_of_scope():
    text = "# Problem Statement\n# Target Personas\n# User Stories\n# Functional Scope\n"
    scan = deterministic_scan(text)
    assert "Out of Scope" in scan["missing_sections"]

def test_detects_vague_terms():
    scan = deterministic_scan("We provide seamless, intuitive onboarding and fast performance.")
    assert "seamless" in scan["vague_terms_detected"]
    assert "intuitive" in scan["vague_terms_detected"]
