"""
Part 1: Session and time modeling, plus BFS. Owner: Hamza.
"""
from collections import deque  # Required by bfs.
from typing import List

from .models import SLOTS_PER_DAY, Availability, Problem, Session


class ModelingPart:

    @staticmethod
    def build_sessions(problem: Problem) -> List[Session]:
        sessions = []

        for course in problem.courses.values():
            sessions.append(
                Session(
                    id=f"{course.id}:L",
                    course_id=course.id,
                    kind="lecture", 
                    year=course.year,
                    specializations=course.specializations,
                    instructor_id=course.lecture_instructor,
                    duration=course.lecture_duration,  
                    groups_total=course.lab_groups
                    
                )
            )
        

            if course.lab_groups > 0 and not course.lab_instructors:
                raise ValueError(
                    f"Course {course.id} has no lab instructors."
                )

            for g in range(1, course.lab_groups +1):

                instructor = course.lab_instructors[
                    (g - 1) % len(course.lab_instructors)
                ]

                sessions.append(
                    Session(
                        id=f"{course.id}:P{g}",
                        course_id=course.id,
                        kind="lab",
                        year=course.year,
                        specializations=course.specializations,
                        instructor_id=instructor,
                        duration=course.lab_duration,  
                        group=g,
                        groups_total=course.lab_groups
                    )
                )
        
        return sessions
        

    @staticmethod
    def times_overlap(day_a, start_a, dur_a, day_b, start_b, dur_b) -> bool:

        if day_a != day_b:
            return False

        end_a = start_a + dur_a
        end_b = start_b + dur_b

        return start_a < end_b and start_b < end_a

    @staticmethod
    def students_overlap(a: Session, b: Session) -> bool:

        if a.year != b.year:
            return False
        
        if not set(a.specializations).intersection(b.specializations):
            return False

        if a.kind == "lecture" or b.kind == "lecture":
            return True

        if a.course_id == b.course_id:
            return a.group == b.group

        na = a.groups_total
        nb = b.groups_total

        if na <= 0 or nb <= 0:
            raise ValueError("groups_total must be positive.")

        return (
            (a.group -1) * nb < b.group * na
            and 
            (b.group -1) * na < a.group * nb
        )
            

    @staticmethod
    def fits_availability(available: Availability, day, start, dur) -> bool:

        if start < 0 or dur <= 0:
            return False

        if start + dur > SLOTS_PER_DAY:
            return False
        
        if available is None:
            return True

        available_slots = available.get(day, set())

        return all(
            slot in available_slots
            for slot in range(start, start + dur)
        )   


# ============================================================================
# Breadth-First Search
# ============================================================================

def bfs(start):
    queue = deque([start])
    visited = {start}

    while queue:
        current = queue.popleft()

        if current.is_final_state():
            return current

        for child in current.get_possible_next_states():

            if child not in visited:
                visited.add(child)
                queue.append(child)

    return None
