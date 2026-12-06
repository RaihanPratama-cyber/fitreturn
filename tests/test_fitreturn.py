import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
from fitreturn import recommend_size, return_risk, outfit_score, ClothsyClient
import pytest

def test_size_regular(): assert recommend_size(98)["size"]=="L"  # 98+8=106 in L
def test_size_slim(): assert recommend_size(96,"slim")["size"]=="M"
def test_size_small(): assert recommend_size(80)["size"]=="XS"
def test_size_range(): 
    with pytest.raises(ValueError): recommend_size(30)
def test_risk_wrong_size_high(): assert return_risk(98,"XS")["verdict"]=="HIGH"
def test_risk_tryon_lowers(): assert return_risk(98,"M",tried_on=True)["risk"] < return_risk(98,"M")["risk"]
def test_outfit_coherent(): assert outfit_score([{"color_family":"navy","formality":3,"worn_count":1}])["score"]==100
def test_outfit_clash(): assert outfit_score([{"color_family":c,"formality":f,"worn_count":1} for c,f in [("a",0),("b",5),("c",0),("d",5)]])["score"]<70
def test_consent_gate():
    with pytest.raises(PermissionError): ClothsyClient(None).try_on("p","g",consent=False,adult=True)
def test_minor_gate():
    with pytest.raises(PermissionError): ClothsyClient(None).try_on("p","g",consent=True,adult=False)
def test_mock_deterministic():
    c=ClothsyClient(None)
    assert c.try_on("p","g",True,True)==c.try_on("p","g",True,True)
def test_between_flag(): assert recommend_size(93)["between"] in (True,False)
