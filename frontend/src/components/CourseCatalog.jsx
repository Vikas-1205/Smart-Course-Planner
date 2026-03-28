import React, { useEffect, useState } from 'react';
import { getCourses, addCourseToPlan } from '../api/client';

export default function CourseCatalog({ onPlanUpdate }) {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadCourses();
  }, []);

  const loadCourses = async () => {
    try {
      const data = await getCourses();
      setCourses(data);
    } catch (err) {
      setError('Failed to load courses');
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = async (courseId) => {
    const semester = window.prompt("Enter semester (e.g., Fall 2024):", "Fall 2024");
    if (!semester) return;

    try {
      await addCourseToPlan(semester, courseId);
      if (onPlanUpdate) onPlanUpdate();
      alert('Course added to plan!');
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to add course');
    }
  };

  if (loading) return <div>Loading catalog...</div>;
  if (error) return <div style={{color: 'var(--danger)'}}>{error}</div>;

  return (
    <div className="catalog-section" style={{marginTop: '3rem'}}>
      <h2>Course Catalog</h2>
      <div className="grid">
        {courses.map(course => (
          <div key={course.id} className="glass-card">
            <h3>{course.id}: {course.name}</h3>
            <p>Credits: {course.credits}</p>
            {course.prerequisites?.length > 0 && (
              <p className="muted" style={{fontSize: '0.875rem'}}>Prereqs: {course.prerequisites.join(', ')}</p>
            )}
            <button onClick={() => handleAdd(course.id)} style={{marginTop: '1rem'}}>Add to Plan</button>
          </div>
        ))}
      </div>
    </div>
  );
}
