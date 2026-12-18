from collections import deque
from typing import List, Dict, Tuple, Set
from src.matching.base import BaseAllocator
from src.models.entities import (
    StudentProfile,
    SupervisorProfile,
    PairwiseScore,
    AllocationPair,
)


def deferred_acceptance(student_preferences, supervisor_rankings, quotas):
    """Match explicit, strict student lists against supervisor rankings."""
    ranks = {
        supervisor: {student: rank for rank, student in enumerate(students)}
        for supervisor, students in supervisor_rankings.items()
    }
    assignments = {supervisor: [] for supervisor in quotas}
    next_proposal = dict.fromkeys(student_preferences, 0)
    free_students = deque(student_preferences)
    while free_students:
        student = free_students.popleft()
        position = next_proposal[student]
        preferences = student_preferences[student]
        if position >= len(preferences):
            continue
        supervisor = preferences[position]
        next_proposal[student] += 1
        pool = assignments[supervisor] + [student]
        pool.sort(key=ranks[supervisor].__getitem__)
        capacity = quotas[supervisor]
        assignments[supervisor] = pool[:capacity]
        free_students.extend(pool[capacity:])
    return assignments


class GaleShapleyAllocator(BaseAllocator):
    """
    Student-Proposing Deferred Acceptance algorithm with Quotas.
    Guarantees weak stability (zero blocking pairs) and student optimality.
    """

    def __init__(self, name: str = "Gale-Shapley (Student-Optimal)"):
        super().__init__(name=name)

    def _run_allocation(
        self,
        students: List[StudentProfile],
        supervisors: List[SupervisorProfile],
        score_matrix: Dict[Tuple[str, str], PairwiseScore],
    ) -> Tuple[List[AllocationPair], List[str], Dict[str, int]]:
        student_map = {s.id: s for s in students}
        supervisor_map = {s.id: s for s in supervisors}
        quotas = {s.id: s.quota for s in supervisors}

        student_preferences: Dict[str, List[str]] = {}
        for s in students:
            sorted_sups = sorted(
                supervisors,
                key=lambda sup: score_matrix[(s.id, sup.id)].total_score,
                reverse=True,
            )
            student_preferences[s.id] = [
                sup.id for sup in sorted_sups
                if score_matrix[(s.id, sup.id)].total_score > 0.0
            ]

        supervisor_preferences: Dict[str, List[str]] = {}
        supervisor_rank_lookup: Dict[str, Dict[str, int]] = {}
        for sup in supervisors:
            sorted_students = sorted(
                students,
                key=lambda st: score_matrix[(st.id, sup.id)].total_score,
                reverse=True,
            )
            supervisor_preferences[sup.id] = [
                st.id for st in sorted_students
                if score_matrix[(st.id, sup.id)].total_score > 0.0
            ]
            supervisor_rank_lookup[sup.id] = {
                st_id: rank + 1
                for rank, st_id in enumerate(supervisor_preferences[sup.id])
            }

        tentative_assignments = deferred_acceptance(student_preferences, supervisor_preferences, quotas)

        pairs: List[AllocationPair] = []
        assigned_student_ids: Set[str] = set()
        remaining_quotas: Dict[str, int] = {}

        for sup_id, assigned_list in tentative_assignments.items():
            remaining_quotas[sup_id] = quotas[sup_id] - len(assigned_list)
            for s_id in assigned_list:
                assigned_student_ids.add(s_id)
                st_obj = student_map[s_id]
                sup_obj = supervisor_map[sup_id]
                score_obj = score_matrix[(s_id, sup_id)]

                st_rank = None
                if sup_id in student_preferences[s_id]:
                    st_rank = student_preferences[s_id].index(sup_id) + 1

                sup_rank = supervisor_rank_lookup[sup_id].get(s_id)

                pairs.append(
                    AllocationPair(
                        student_id=s_id,
                        student_name=st_obj.name,
                        supervisor_id=sup_id,
                        supervisor_name=sup_obj.name,
                        match_score=score_obj.total_score,
                        student_rank_of_supervisor=st_rank,
                        supervisor_rank_of_student=sup_rank,
                    )
                )

        unassigned_ids = [s.id for s in students if s.id not in assigned_student_ids]
        return pairs, unassigned_ids, remaining_quotas

