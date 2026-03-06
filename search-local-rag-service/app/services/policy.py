from __future__ import annotations

from typing import Dict, List


class PolicyService:
    def filter(self, ranked: List[Dict], user_roles: List[str], user_age: int) -> List[Dict]:
        out = []
        for item in ranked:
            license_name = item.get("license", "campus")
            audience_age = int(item.get("audience_age", 18))
            allowed = True

            if license_name == "restricted" and "faculty" not in user_roles:
                allowed = False
            if audience_age > user_age:
                allowed = False

            if allowed:
                out.append(item)
        return out
