class CourseValidator:
    @staticmethod
    def validate_prerequisites(course, completed_courses):
        """
        Check if the completed_courses satisfy the prerequisites of course.
        completed_courses: list of course_ids
        """
        prereq_ids = [p.prereq_id for p in course.prerequisites]
        for prereq_id in prereq_ids:
            if prereq_id not in completed_courses:
                return False, f"Missing prerequisite: {prereq_id}"
        return True, ""
        
    @staticmethod
    def validate_credit_limit(current_credits, new_course_credits, max_credits=18):
        """
        Check if adding new_course_credits exceeds max_credits.
        """
        if current_credits + new_course_credits > max_credits:
            return False, f"Exceeds maximum credit limit of {max_credits}"
        return True, ""
