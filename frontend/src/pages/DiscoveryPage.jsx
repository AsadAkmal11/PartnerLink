import { useEffect, useState } from 'react';
import { Field, PageHead, PersonCard, ReachOut, Segmented } from '../components/ui.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { api } from '../services/api.js';
import { ROUTES } from '../routes/paths.js';

export default function DiscoveryPage() {
  const { user } = useAuth();
  const isFaculty = user?.role === 'professor';
  const [tab, setTab] = useState('students');
  const [search, setSearch] = useState('');
  const [skill, setSkill] = useState('');
  const [domain, setDomain] = useState('');
  const [students, setStudents] = useState([]);
  const [professors, setProfessors] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoading(true);
      setError('');
      try {
        if (tab === 'students') {
          const data = await api.students({ search, skill, domain });
          if (!cancelled) setStudents(data);
        } else {
          const data = await api.professors({ search, domain });
          if (!cancelled) setProfessors(data);
        }
      } catch (err) {
        if (!cancelled) setError(err.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    const timer = setTimeout(load, 200);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [tab, search, skill, domain]);

  const list = tab === 'students' ? students : professors;

  return (
    <>
      <PageHead label="02 — Discovery" title="The directory.">
        {isFaculty
          ? 'Browse GIKI students by skill and research interest, and reach out to the ones you want on your projects.'
          : 'Filter GIKI peers by skill and research domain, or find an approved faculty supervisor and the projects they are offering.'}
      </PageHead>

      <div className="section-head rise" style={{ '--d': 140 }}>
        <Segmented
          label="Directory"
          value={tab}
          onChange={setTab}
          options={[
            { value: 'students', label: 'Students' },
            { value: 'faculty', label: 'Faculty' },
          ]}
        />
        <p className="label" aria-live="polite">
          {loading ? 'Searching…' : `${list.length} ${tab === 'students' ? 'students' : 'professors'}`}
        </p>
      </div>

      <div className="filters rise" style={{ '--d': 180 }}>
        <Field label="Search">
          <input className="input" value={search} onChange={(e) => setSearch(e.target.value)} placeholder={tab === 'students' ? 'Name or program' : 'Name, email or department'} />
        </Field>
        {tab === 'students' && (
          <Field label="Skill">
            <input className="input" value={skill} onChange={(e) => setSkill(e.target.value)} placeholder="e.g. PyTorch" />
          </Field>
        )}
        <Field label="Research domain">
          <input className="input" value={domain} onChange={(e) => setDomain(e.target.value)} placeholder="e.g. Robotics" />
        </Field>
      </div>

      <section className="section">
        {error && <p className="err">{error}</p>}
        {!loading && !error && list.length === 0 && (
          <p className="empty">
            {tab === 'students' ? 'No students match these filters.' : 'No approved faculty match these filters.'}
          </p>
        )}
        <ul className="grid-3" key={tab}>
          {tab === 'students'
            ? students.map((s, i) => (
                <PersonCard
                  key={s.id}
                  index={i}
                  name={s.name}
                  avatar={s.avatar}
                  role={s.program || s.email}
                  bio={s.bio}
                  tags={s.skills.slice(0, 4).map((x) => x.name)}
                  domains={s.desired_domains.slice(0, 2).map((d) => d.name)}
                  foot={
                    <>
                      <span>{s.cgpa != null ? `CGPA ${s.cgpa.toFixed(2)}` : 'CGPA —'}</span>
                      <ReachOut email={s.email} subject={isFaculty ? 'FYP project opportunity' : 'FYP group at PartnerLink'} />
                    </>
                  }
                />
              ))
            : professors.map((p, i) => (
                <PersonCard
                  key={p.id}
                  index={i}
                  name={p.name}
                  avatar={p.avatar}
                  role={p.department}
                  bio={p.bio}
                  domains={p.domains.map((d) => d.name)}
                  projects={p.projects}
                  projectsLink={`${ROUTES.PROJECTS}?search=${encodeURIComponent(p.name)}`}
                  foot={
                    <>
                      <span>Approved faculty</span>
                      <ReachOut email={p.email} subject="FYP supervision" />
                    </>
                  }
                />
              ))}
        </ul>
      </section>
    </>
  );
}
