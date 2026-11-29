"""External (CADICA) validation is served as its own record, never merged into ARCADE metrics."""
from app.evaluation_catalog import catalog


def test_external_record_is_separate_and_labelled():
    runs = catalog()["runs"]
    external = [r for r in runs if r["record_type"] == "external_validation_report"]
    assert len(external) == 1
    run = external[0]
    assert run["dataset"]["name"] == "CADICA" and run["dataset"]["split"] == "external"
    assert run["protocol"]["independent_final_test"] is False
    names = {m["name"] for m in run["metrics"]}
    assert {"Lesion recall", "Lesion precision", "Lesion F1", "Frame sensitivity", "Frame specificity", "Frame AUC-ROC"} <= names
    assert run["confusion"]["tp"] >= 0 and run["severity_agreement"]["graded"] >= 0
    assert run["evidence_source"]["report_sha256"]
    assert {"p50_70", "p70_90"} <= set(run["recall_by_label"]) and run["frame_confusion"]["tn"] >= 0
    # ARCADE records keep Dice and IoU first and are untouched by the external record.
    arcade = [r for r in runs if r["record_type"] == "imported_release_validation_report"]
    assert len(arcade) == 2 and all(r["metrics"][0]["name"] == "Dice" for r in arcade)


def test_operating_point_candidate_is_labelled_and_not_connected():
    runs = [r for r in catalog()["runs"] if r["record_type"] == "operating_point_candidate_report"]
    assert len(runs) == 1
    run = runs[0]
    assert run["operating_point"]["score_threshold"] == 0.6
    assert "CANDIDATE" in run["operating_point"]["decision"]
    assert run["protocol"]["independent_final_test"] is False
    from app.trained_release import RELEASE
    assert next(m for m in RELEASE["models"] if m["task"] == "stenosis")["score_threshold"] != 0.6
    assert any("Not connected to inference" in text for text in run["limitations"])


def test_3d_xai_record_is_labelled_development_evidence():
    from app.evaluation_catalog import catalog
    run = next(r for r in catalog()["runs"] if r["id"] == "imagecas-3d-128:xai-faithfulness-10-cases")
    assert run["dimension"] == "3D" and run["protocol"]["independent_final_test"] is False
    gate = next(m for m in run["metrics"] if m["name"] == "Grad-CAM deletion gate (cases passing)")
    assert gate["value"] == 10
    text = " ".join(run["limitations"])
    assert "development validation split" in text and "mixed" in text and "randomization" in text
