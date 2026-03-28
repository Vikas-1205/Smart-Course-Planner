import React, { useState, useEffect, useRef } from 'react';
import { getCourses, getPlans, addCourseToPlan, removeCourseFromPlan, askAiAdvisor } from './api/client';
import './App.css';

function App() {
  const [courses, setCourses] = useState([]);
  const [plans, setPlans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [aiQuery, setAiQuery] = useState('');
  const [aiResponse, setAiResponse] = useState('');
  const [aiLoading, setAiLoading] = useState(false);
  const [activeNav, setActiveNav] = useState('Home');
  const [activityLog, setActivityLog] = useState([]);

  const [showNotifications, setShowNotifications] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [showProfile, setShowProfile] = useState(false);
  const [notifications, setNotifications] = useState([
    { id: 1, text: 'Welcome to Smart Course Planner!', time: 'Just now', read: false },
    { id: 2, text: 'Check prerequisites before adding courses.', time: '5 min ago', read: false },
    { id: 3, text: 'Plan your semester early for best results.', time: '1 hour ago', read: true },
  ]);
  const [settings, setSettings] = useState({ darkMode: false, emailAlerts: true, maxCredits: 18 });

  const notifRef = useRef(null);
  const settingsRef = useRef(null);
  const profileRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (notifRef.current && !notifRef.current.contains(e.target)) setShowNotifications(false);
      if (settingsRef.current && !settingsRef.current.contains(e.target)) setShowSettings(false);
      if (profileRef.current && !profileRef.current.contains(e.target)) setShowProfile(false);
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => { loadData(); }, []);

  const loadData = async () => {
    try {
      const [c, p] = await Promise.all([getCourses(), getPlans()]);
      setCourses(c);
      setPlans(p);
    } catch { setError('Failed to load data'); }
    finally { setLoading(false); }
  };

  const addActivity = (text) => {
    setActivityLog(prev => [{ id: Date.now(), text, time: new Date().toLocaleTimeString() }, ...prev]);
  };

  const handleAddCourse = async (courseId) => {
    const semester = window.prompt("Enter semester (e.g., Fall 2024):", "Fall 2024");
    if (!semester) return;
    try {
      await addCourseToPlan(semester, courseId);
      const p = await getPlans();
      setPlans(p);
      addActivity(`Added ${courseId} to ${semester}`);
      setNotifications(prev => [{ id: Date.now(), text: `Added ${courseId} to ${semester}`, time: 'Just now', read: false }, ...prev]);
    } catch (err) { alert(err.response?.data?.error || 'Failed to add course'); }
  };

  const handleRemoveCourse = async (planId, name) => {
    try {
      await removeCourseFromPlan(planId);
      const p = await getPlans();
      setPlans(p);
      addActivity(`Removed ${name || 'course'} from plan`);
    } catch { alert('Failed to remove course'); }
  };

  const handleAiAsk = async () => {
    if (!aiQuery.trim()) return;
    setAiLoading(true);
    const q = aiQuery;
    try {
      const data = await askAiAdvisor(q, plans);
      setAiResponse(data.response);
      setAiQuery('');
      addActivity(`Asked AI: "${q}"`);
    } catch { setAiResponse('Failed to get response.'); }
    finally { setAiLoading(false); }
  };

  const markAllRead = () => setNotifications(prev => prev.map(n => ({ ...n, read: true })));
  const togglePopover = (which) => {
    setShowNotifications(which === 'notif' ? !showNotifications : false);
    setShowSettings(which === 'settings' ? !showSettings : false);
    setShowProfile(which === 'profile' ? !showProfile : false);
  };

  const navItems = ['Home', 'Courses', 'Plan', 'AI Advisor', 'Activity'];
  const unreadCount = notifications.filter(n => !n.read).length;
  const grouped = plans.reduce((acc, plan) => { acc[plan.semester] = acc[plan.semester] || []; acc[plan.semester].push(plan); return acc; }, {});
  const totalCredits = plans.reduce((sum, p) => sum + (p.course?.credits || 0), 0);
  const totalCourses = courses.length;
  const plannedCourses = plans.length;
  const pct = totalCourses > 0 ? Math.round((plannedCourses / totalCourses) * 100) : 0;

  // SVG donut chart values
  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (pct / 100) * circumference;

  if (loading) return <div className="loading">Loading Smart Course Planner...</div>;

  /* ===== INLINE JSX BLOCKS ===== */
  const profileBlock = (
    <div className="profile-card">
      <div className="profile-avatar">S</div>
      <div className="profile-name">Student</div>
      <div className="profile-subtitle">Undergraduate</div>
      <div className="stats-row">
        <div className="stat-item">
          <div className="stat-icon">📚</div>
          <div className="stat-value">{totalCredits}</div>
          <div className="stat-label">Total Credits</div>
        </div>
        <div className="stat-item">
          <div className="stat-icon">✅</div>
          <div className="stat-value">{plannedCourses}</div>
          <div className="stat-label">Planned Courses</div>
        </div>
      </div>
      {/* PROGRESS GRAPH */}
      <div className="progress-section">
        <div className="progress-title">Course Progress</div>
        <div className="donut-wrapper">
          <svg className="donut-svg" viewBox="0 0 128 128">
            <circle cx="64" cy="64" r={radius} fill="none" stroke="rgba(0,0,0,0.06)" strokeWidth="12" />
            <circle cx="64" cy="64" r={radius} fill="none" stroke="#4a6741" strokeWidth="12"
              strokeDasharray={circumference} strokeDashoffset={offset}
              strokeLinecap="round" transform="rotate(-90 64 64)"
              style={{ transition: 'stroke-dashoffset 0.6s ease' }} />
          </svg>
          <div className="donut-label">
            <span className="donut-pct">{pct}%</span>
            <span className="donut-sub">{plannedCourses}/{totalCourses}</span>
          </div>
        </div>
        <div className="progress-bar-row">
          <div className="progress-bar-bg">
            <div className="progress-bar-fill" style={{ width: `${pct}%` }} />
          </div>
          <span className="progress-bar-text">{plannedCourses} of {totalCourses} courses planned</span>
        </div>
      </div>
    </div>
  );

  const aiBlock = (
    <div className="ai-card">
      <div className="ai-card-header">
        <span className="ai-card-title">AI Advisor</span>
        <span className="ai-badge">Beta</span>
      </div>
      {aiResponse && <div className="ai-response">{aiResponse}</div>}
      <div className="ai-input-row">
        <input className="ai-input" placeholder="Ask about your courses..."
          value={aiQuery}
          onChange={(e) => setAiQuery(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleAiAsk()} />
        <button className="ai-send-btn" onClick={handleAiAsk} disabled={aiLoading}>
          {aiLoading ? '...' : 'Ask'}
        </button>
      </div>
    </div>
  );

  const coursesBlock = (
    <>
      <div className="panel-header">
        <h2 className="panel-title">Courses</h2>
        <div className="filter-pill">
          All Courses
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="6 9 12 15 18 9"/></svg>
        </div>
      </div>
      {error && <div className="error-text">{error}</div>}
      <div className="course-list">
        {courses.map(course => (
          <div key={course.id} className="course-card">
            <div className="course-progress-badge">{course.credits} Credits</div>
            {course.prerequisites?.length > 0 && (
              <div className="course-category">Requires: {course.prerequisites.join(', ')}</div>
            )}
            <div className="course-name">{course.name}</div>
            <div className="course-meta">
              <span className="course-dates">{course.id}</span>
              <span className="course-credits-badge">{course.credits} cr</span>
            </div>
            <button className="add-btn" onClick={() => handleAddCourse(course.id)} title="Add to plan">+</button>
          </div>
        ))}
      </div>
    </>
  );

  const planBlock = (
    <>
      <div className="schedule-header">
        <h2 className="panel-title">My Plan</h2>
        <div className="schedule-nav">
          <button className="schedule-nav-btn">‹</button>
          <button className="schedule-nav-btn">›</button>
        </div>
      </div>
      <div className="schedule-list">
        {Object.entries(grouped).map(([semester, semesterPlans]) =>
          semesterPlans.map(plan => (
            <div key={plan.id} className="schedule-card">
              <div className="schedule-time-badge">{semester}<span className="schedule-time-check">✓</span></div>
              <div className="schedule-category">
                {plan.course?.prerequisites?.length > 0 ? `Prereqs: ${plan.course.prerequisites.join(', ')}` : 'No prerequisites'}
              </div>
              <div className="schedule-title">{plan.course?.name}</div>
              <div className="schedule-actions"><button className="schedule-menu-btn">···</button></div>
              <button className="remove-btn" onClick={() => handleRemoveCourse(plan.id, plan.course?.name)}>Remove</button>
            </div>
          ))
        )}
        {plans.length === 0 && (
          <div className="schedule-card"><div className="empty-state">No courses planned yet. Add courses from the catalog.</div></div>
        )}
      </div>
    </>
  );

  const activityBlock = (
    <div className="activity-panel">
      <div className="panel-header"><h2 className="panel-title">Recent Activity</h2></div>
      {activityLog.length === 0 ? (
        <div className="activity-empty">No activity yet. Add or remove courses to see your history.</div>
      ) : (
        <div className="activity-list">
          {activityLog.map(item => (
            <div key={item.id} className="activity-item">
              <div className="activity-dot-col"><div className="activity-dot" /></div>
              <div>
                <div className="activity-text">{item.text}</div>
                <div className="activity-time">{item.time}</div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );

  /* ===== VIEW SWITCHING ===== */
  const renderContent = () => {
    switch (activeNav) {
      case 'Courses':
        return (
          <div className="dashboard">
            <div className="left-panel">{profileBlock}</div>
            <div className="center-panel">{coursesBlock}</div>
            <div className="right-panel">{planBlock}</div>
          </div>
        );
      case 'Plan':
        return (
          <div className="dashboard plan-view">
            <div className="left-panel">{profileBlock}</div>
            <div className="plan-full">{planBlock}</div>
          </div>
        );
      case 'AI Advisor':
        return (
          <div className="dashboard ai-view">
            <div className="ai-full">{aiBlock}</div>
            <div className="right-panel">{planBlock}</div>
          </div>
        );
      case 'Activity':
        return (
          <div className="dashboard activity-view">
            <div className="left-panel">{profileBlock}</div>
            <div className="center-panel">{activityBlock}</div>
            <div className="right-panel">{planBlock}</div>
          </div>
        );
      default:
        return (
          <div className="dashboard">
            <div className="left-panel">{profileBlock}{aiBlock}</div>
            <div className="center-panel">{coursesBlock}</div>
            <div className="right-panel">{planBlock}</div>
          </div>
        );
    }
  };

  return (
    <>
      <nav className="top-nav">
        <div className="nav-logo" onClick={() => setActiveNav('Home')} style={{cursor:'pointer'}}>S</div>
        <div className="nav-links">
          {navItems.map(item => (
            <a key={item} href="#" className={activeNav === item ? 'active' : ''} onClick={(e) => { e.preventDefault(); setActiveNav(item); }}>{item}</a>
          ))}
        </div>
        <div className="nav-icons">
          <div className="popover-anchor" ref={notifRef}>
            <button className="nav-icon-btn" onClick={() => togglePopover('notif')}>🔔{unreadCount > 0 && <span className="badge-dot">{unreadCount}</span>}</button>
            {showNotifications && (
              <div className="popover popover-right">
                <div className="popover-header"><span className="popover-title">Notifications</span><button className="popover-action" onClick={markAllRead}>Mark all read</button></div>
                <div className="popover-body">
                  {notifications.map(n => (
                    <div key={n.id} className={`notif-item ${n.read ? '' : 'notif-unread'}`}>
                      <div className="notif-dot">{n.read ? '' : '●'}</div>
                      <div><div className="notif-text">{n.text}</div><div className="notif-time">{n.time}</div></div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
          <div className="popover-anchor" ref={settingsRef}>
            <button className="nav-icon-btn" onClick={() => togglePopover('settings')}>⚙️</button>
            {showSettings && (
              <div className="popover popover-right">
                <div className="popover-header"><span className="popover-title">Settings</span></div>
                <div className="popover-body">
                  <label className="setting-row"><span>Dark Mode</span><input type="checkbox" checked={settings.darkMode} onChange={(e) => setSettings(s => ({ ...s, darkMode: e.target.checked }))} /></label>
                  <label className="setting-row"><span>Email Alerts</span><input type="checkbox" checked={settings.emailAlerts} onChange={(e) => setSettings(s => ({ ...s, emailAlerts: e.target.checked }))} /></label>
                  <label className="setting-row"><span>Max Credits</span><input type="number" className="setting-input" value={settings.maxCredits} onChange={(e) => setSettings(s => ({ ...s, maxCredits: parseInt(e.target.value) || 18 }))} /></label>
                </div>
              </div>
            )}
          </div>
          <div className="popover-anchor" ref={profileRef}>
            <button className="nav-icon-btn" onClick={() => togglePopover('profile')}>👤</button>
            {showProfile && (
              <div className="popover popover-right">
                <div className="popover-header"><span className="popover-title">Profile</span></div>
                <div className="popover-body">
                  <div className="profile-popup-info"><div className="profile-popup-avatar">S</div><div><div className="profile-popup-name">Student</div><div className="profile-popup-email">student@university.edu</div></div></div>
                  <div className="profile-popup-stats">
                    <div className="profile-popup-stat"><span className="profile-popup-stat-val">{plannedCourses}</span><span className="profile-popup-stat-lbl">Courses</span></div>
                    <div className="profile-popup-stat"><span className="profile-popup-stat-val">{totalCredits}</span><span className="profile-popup-stat-lbl">Credits</span></div>
                    <div className="profile-popup-stat"><span className="profile-popup-stat-val">{Object.keys(grouped).length}</span><span className="profile-popup-stat-lbl">Semesters</span></div>
                  </div>
                  <button className="profile-logout-btn">Log Out</button>
                </div>
              </div>
            )}
          </div>
        </div>
      </nav>
      {renderContent()}
    </>
  );
}

export default App;
