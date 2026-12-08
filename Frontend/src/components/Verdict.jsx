/** Direct Yes / No answer: will this patient deteriorate in the next 12 hours? */
export default function Verdict({ yes, reliability, hour }) {
  const share = (v) => `${Math.round(v * 100)}%`;
  return (
    <div className={`card verdict ${yes ? "yes" : "no"}`} role="status">
      <div className="verdict-question">
        Will this patient deteriorate in the next 12 hours?
        {hour != null && ` (from the reading at hour ${Math.round(hour)})`}
      </div>
      <div className="verdict-answer">{yes ? "Yes, deterioration predicted" : "No deterioration predicted"}</div>
      <p>
        {yes
          ? "Review this patient now."
          : "This does not rule it out. Keep routine monitoring and use clinical judgement."}
      </p>
      {reliability && (
        <p className="small-text">
          {yes
            ? `In testing, only ${share(reliability.yes_correct)} of “Yes” answers were followed by deterioration, so false alarms are common.`
            : `In testing, ${share(reliability.no_correct)} of “No” answers were correct.`}
          {` The model caught ${share(reliability.detected)} of deteriorating cases.`}
        </p>
      )}
    </div>
  );
}
