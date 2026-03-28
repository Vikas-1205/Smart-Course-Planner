import React, { useEffect, useState } from 'react';
import { getPlans, removeCourseFromPlan } from '../api/client';

export default function PlanView({ refreshTrigger }) {
  const [plans, setPlans] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPlans();
  }, [refreshTrigger]);

  const loadPlans = async () => {
    try {
      const data = await getPlans();
      setPlans(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleRemove = async (planId) => {
    try {
      await removeCourseFromPlan(planId);
      loadPlans();
    } catch (err) {
      alert('Failed to remove course');
    }
  };

  if (loading) return <div>Loading plans...</div>;

  const grouped = plans.reduce((acc, plan) => {
    acc[plan.semester] = acc[plan.semester] || [];
    acc[plan.semester].push(plan);
    return acc;
  }, {});

  return (
    <div className="plan-section" style={{marginTop: '3rem'}}>
      <h2>My Plan</h2>
      {Object.entries(grouped).map(([semester, semesterPlans]) => (
        <div key={semester} className="semester-block" style={{marginBottom: '2rem'}}>
          <h3 style={{borderBottom: '1px solid var(--border)', paddingBottom: '0.5rem'}}>{semester}</h3>
          <div className="grid">
            {semesterPlans.map(plan => (
              <div key={plan.id} className="glass-card">
                <h4>{plan.course?.id}: {plan.course?.name}</h4>
                <p>Credits: {plan.course?.credits}</p>
                <button className="danger" onClick={() => handleRemove(plan.id)} style={{marginTop: '1rem'}}>Remove</button>
              </div>
            ))}
          </div>
        </div>
      ))}
      {plans.length === 0 && <p className="muted">No courses in plan yet.</p>}
    </div>
  );
}
