import url_scoring


def test_neural_model_is_loaded_without_changing_default_verdict(monkeypatch):
    """La MLP puede estar disponible sin alterar la ruta actual de decisión."""
    assert url_scoring.neural_model_loaded()
    monkeypatch.delenv("PHISHING_ENABLE_NEURAL_ENSEMBLE", raising=False)
    result = url_scoring.score_url("https://github.com/login")
    assert result["neural_score"] is not None
    assert result["neural_ensemble_enabled"] is False
    assert result["source"] != "neural_ensemble"


def test_neural_ensemble_is_opt_in(monkeypatch):
    monkeypatch.setenv("PHISHING_ENABLE_NEURAL_ENSEMBLE", "1")
    result = url_scoring.score_url("http://paypa1.com/login")
    assert result["neural_score"] is not None
    assert result["neural_ensemble_enabled"] is True
