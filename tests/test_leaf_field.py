import numpy as np
import pytest
from backend import leaf
from src.localization import get_leaf_check_guidance

def test_weak_evidence(monkeypatch):
    scores=np.zeros((2,38))
    scores[:,8]=3
    monkeypatch.setattr(leaf,'field_model',lambda:(np.zeros((2,38)),np.array([4,0]),[8,11]))
    assert leaf.screen(scores)==(8,'tentative')
    scores[:,8]=0
    scores[:,11]=3
    assert leaf.screen(scores)==(None,'uncertain')

@pytest.mark.parametrize("language",["hi","en","bn"])
def test_field_advice(monkeypatch,language):
    monkeypatch.setattr(leaf,'classify',lambda data:(8,"tentative"))
    for crop,assessment in [("","tentative"),("ধান","unsupported"),("আলু","conflict")]:
        result=leaf.analyze("photo",get_leaf_check_guidance(crop,"",True,language))
        assert result["assessment"]==assessment
        assert result["summary"] and len(result["next_steps"])==3


def test_model_unavailable_keeps_photo_eligible_for_review(monkeypatch):
    from fastapi import HTTPException

    def offline(image):
        raise HTTPException(503)
    monkeypatch.setattr(leaf, 'classify', offline)
    result = leaf.analyze('photo', get_leaf_check_guidance('', '', True, 'bn'))
    assert result['assessment'] == 'unavailable'
    assert result['next_steps']
