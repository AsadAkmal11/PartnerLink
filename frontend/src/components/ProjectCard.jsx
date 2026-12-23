import { Avatar, Button, ReachOut } from './ui.jsx';

export default function ProjectCard({
  project,
  index = 0,
  owner,
  readonly,
  busy,
  studentId,
  canJoin,
  onEdit,
  onToggle,
  onDelete,
  onJoin,
  onLeave,
  onRemoveMember,
}) {
  const closed = project.status === 'CLOSED';
  const members = project.members ?? [];
  const joined = Boolean(studentId) && members.some((m) => m.id === studentId);
  const full = members.length >= project.team_size;
  return (
    <li className={'project' + (closed ? ' project-closed' : '')} style={{ '--n': index }}>
      <div className="project-top">
        <span className="label">
          {String(index + 1).padStart(2, '0')} · {members.length}/{project.team_size} joined
        </span>
        {closed && <span className="stamp stamp-REJECTED">Closed</span>}
        {!closed && joined && <span className="stamp stamp-APPROVED">Joined</span>}
        {!closed && !joined && full && <span className="stamp">Full</span>}
      </div>
      <h3 className="project-title">{project.title}</h3>
      <p className="person-role prof-line">
        <Avatar src={project.professor.avatar} name={project.professor.name} size={24} />
        <span>
          {project.professor.name} · {project.professor.department}
        </span>
      </p>
      <p className="project-summary">{project.summary}</p>
      {(project.domains.length > 0 || project.skills.length > 0) && (
        <div className="tags">
          {project.domains.map((d) => (
            <span key={d.id} className="tag tag-domain">
              {d.name}
            </span>
          ))}
          {project.skills.map((d) => (
            <span key={d.id} className="tag">
              {d.name}
            </span>
          ))}
        </div>
      )}
      {!readonly && (
        <div className="project-foot">
          {members.length > 0 && (owner || joined) && (
            <div className="offers offers-people" style={{ marginBottom: 14 }}>
              <span className="label">Team</span>
              <ul>
                {members.map((m) => (
                  <li key={m.id}>
                    <Avatar src={m.avatar} name={m.name} size={28} />
                    <div>
                      {m.name}
                      <span>
                        {m.program || 'Student'} ·{' '}
                        {m.id !== studentId && (
                          <ReachOut className="link" email={m.email} subject={`FYP: ${project.title}`}>
                            Reach out
                          </ReachOut>
                        )}
                        {m.id === studentId && 'You'}
                        {owner && onRemoveMember && (
                          <>
                            {' · '}
                            <button
                              type="button"
                              className="link"
                              aria-label={`Remove ${m.name}`}
                              disabled={busy}
                              onClick={() => onRemoveMember(project, m)}
                            >
                              Remove
                            </button>
                          </>
                        )}
                      </span>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          )}
          {owner ? (
            <div className="row-act">
              <Button size="sm" onClick={() => onEdit(project)} disabled={busy}>
                Edit
              </Button>
              <Button size="sm" onClick={() => onToggle(project)} disabled={busy}>
                {closed ? 'Reopen' : 'Close'}
              </Button>
              <Button size="sm" onClick={() => onDelete(project)} disabled={busy}>
                Delete
              </Button>
            </div>
          ) : (
            <div className="row-act">
              {canJoin &&
                (joined ? (
                  <Button size="sm" onClick={() => onLeave(project)} disabled={busy}>
                    {busy ? 'Leaving…' : 'Leave'}
                  </Button>
                ) : (
                  <Button size="sm" variant="solid" onClick={() => onJoin(project)} disabled={busy || full || closed}>
                    {busy ? 'Joining…' : closed ? 'Closed' : full ? 'Team full' : 'Join project'}
                  </Button>
                ))}
              <ReachOut
                as="button"
                email={project.professor.email}
                subject={`FYP: ${project.title}`}
                variant={canJoin ? undefined : 'solid'}
              >
                Reach out
              </ReachOut>
            </div>
          )}
        </div>
      )}
    </li>
  );
}
