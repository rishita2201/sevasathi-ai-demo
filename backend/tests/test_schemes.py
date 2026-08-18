import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.scheme_engine import recommend_schemes

SCHEMES = [
    {
        "id": "s1", "name": "PMEGP", "short_code": "PMEGP",
        "eligibility_rules": {"min_investment_lakh": 0, "max_investment_lakh": 50,
                               "business_types": ["Manufacturing"], "new_enterprise_only": True,
                               "states": ["ANY"], "gender_priority": ["ANY"]},
    },
    {
        "id": "s2", "name": "MUDRA", "short_code": "MUDRA",
        "eligibility_rules": {"min_investment_lakh": 0, "max_investment_lakh": 10,
                               "business_types": ["ANY"], "new_enterprise_only": False,
                               "states": ["ANY"], "gender_priority": ["ANY"]},
    },
    {
        "id": "s3", "name": "Stand-Up India", "short_code": "SUI",
        "eligibility_rules": {"min_investment_lakh": 10, "max_investment_lakh": 100,
                               "business_types": ["Manufacturing"], "new_enterprise_only": True,
                               "states": ["ANY"], "gender_priority": ["Woman"]},
    },
]


def test_matching_profile_returns_recommendations():
    profile = {"annual_turnover_lakh": 45, "business_type": "Manufacturing", "employees": 18,
               "age_years": 1, "state": "Tamil Nadu", "owner_gender": "Woman"}
    results = recommend_schemes(SCHEMES, profile)
    names = [r["name"] for r in results]
    assert "PMEGP" in names
    assert "Stand-Up India" in names


def test_results_sorted_by_match_score_desc():
    profile = {"annual_turnover_lakh": 45, "business_type": "Manufacturing", "employees": 18,
               "age_years": 1, "state": "Tamil Nadu", "owner_gender": "Woman"}
    results = recommend_schemes(SCHEMES, profile)
    scores = [r["match_score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_low_turnover_still_matches_mudra():
    profile = {"annual_turnover_lakh": 5, "business_type": "Trading", "employees": 2,
               "age_years": 2, "state": "Kerala", "owner_gender": "Man"}
    results = recommend_schemes(SCHEMES, profile)
    names = [r["name"] for r in results]
    assert "MUDRA" in names


def test_every_result_has_reasons():
    profile = {"annual_turnover_lakh": 45, "business_type": "Manufacturing", "employees": 18,
               "age_years": 1, "state": "Tamil Nadu", "owner_gender": "Woman"}
    results = recommend_schemes(SCHEMES, profile)
    for r in results:
        assert len(r["reasons"]) > 0
