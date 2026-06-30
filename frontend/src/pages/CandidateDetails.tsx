import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import { ArrowLeft, ExternalLink, AlertTriangle, MapPin, Link as LinkIcon, Info } from 'lucide-react';

export default function CandidateDetails() {
  const { id } = useParams();
  const [candidate, setCandidate] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axios.get(`http://localhost:8000/api/candidates/${id}`)
      .then(res => setCandidate(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="p-8">Loading...</div>;
  if (!candidate) return <div className="p-8 text-red-600">Candidate not found</div>;

  const profile = candidate.canonical_profile?.profile_data || {};
  const warnings = candidate.canonical_profile?.warnings || [];
  const provenances = candidate.provenances || [];

  const getSourcesForField = (field: string) => {
    return provenances
      .filter((p: any) => p.field === field)
      .map((p: any) => p.source)
      .filter((val: any, i: number, arr: any[]) => arr.indexOf(val) === i);
  };
  
  const emailSources = getSourcesForField('emails');
  const phoneSources = getSourcesForField('phones');

  return (
    <div className="space-y-6 max-w-5xl mx-auto pb-12">
      <Link to="/candidates" className="inline-flex items-center text-sm font-medium text-gray-500 hover:text-gray-900 transition-colors">
        <ArrowLeft className="w-4 h-4 mr-2" /> Back to candidates
      </Link>

      {/* Header */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">{profile.full_name || candidate.name}</h1>
          <p className="text-lg text-gray-500 mt-1">{profile.headline || candidate.title || 'No headline available'}</p>
        </div>
        <div className="text-right">
          <div className="text-2xl font-bold text-brand-600">
            {profile.overall_confidence ? `${(profile.overall_confidence * 100).toFixed(0)}%` : 'N/A'}
          </div>
          <div className="text-sm font-medium text-gray-500">Confidence Score</div>
        </div>
      </div>

      {warnings.length > 0 && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4">
          <h3 className="flex items-center text-yellow-800 font-semibold mb-2">
            <AlertTriangle className="w-5 h-5 mr-2" /> Validation Warnings
          </h3>
          <ul className="list-disc list-inside text-sm text-yellow-700 space-y-1">
            {warnings.map((w: any, idx: number) => (
              <li key={idx}><strong>{w.field}</strong>: {w.issue}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        {/* Left Column */}
        <div className="space-y-6 md:col-span-1">
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Contact Info</h3>
            <div className="space-y-3 text-sm break-words">
              <div>
                <span className="text-gray-500 block mb-1">Emails</span>
                {(profile.emails || [candidate.email]).map((e: any, i: number) => {
                  const isObj = typeof e === 'object' && e !== null;
                  const value = isObj ? e.value : e;
                  const itemSources = isObj ? Array.from(new Set([e.source, ...(e.corroborated_by || [])])) : emailSources;
                  
                  return (
                    <div key={i} className="flex items-center gap-1 group relative w-max cursor-default">
                      <span>{value}</span>
                      {itemSources.length > 0 && (
                        <div className="relative flex items-center justify-center">
                          <Info className="w-3.5 h-3.5 text-gray-400 group-hover:text-brand-500 transition-colors" />
                          <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-max bg-gray-800 text-white text-xs rounded py-1 px-2 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
                            <div className="capitalize">Sources: {itemSources.join(', ')}</div>
                            <div className="absolute top-full left-1/2 -translate-x-1/2 -mt-1 border-4 border-transparent border-t-gray-800"></div>
                          </div>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
              <div>
                <span className="text-gray-500 block mb-1">Phones</span>
                {profile.phones && profile.phones.length > 0 
                  ? profile.phones.map((p: any, i: number) => {
                      const isObj = typeof p === 'object' && p !== null;
                      const value = isObj ? p.value : p;
                      const itemSources = isObj ? Array.from(new Set([p.source, ...(p.corroborated_by || [])])) : phoneSources;
                      
                      return (
                        <div key={i} className="flex items-center gap-1 group relative w-max cursor-default">
                          <span>{value}</span>
                          {itemSources.length > 0 && (
                            <div className="relative flex items-center justify-center">
                              <Info className="w-3.5 h-3.5 text-gray-400 group-hover:text-brand-500 transition-colors" />
                              <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-max bg-gray-800 text-white text-xs rounded py-1 px-2 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
                                <div className="capitalize">Sources: {itemSources.join(', ')}</div>
                                <div className="absolute top-full left-1/2 -translate-x-1/2 -mt-1 border-4 border-transparent border-t-gray-800"></div>
                              </div>
                            </div>
                          )}
                        </div>
                      );
                    })
                  : <div>{candidate.phone || '-'}</div>}
              </div>
              {profile.location && (
                <div className="flex items-start mt-2">
                  <MapPin className="w-4 h-4 text-gray-400 mr-2 mt-0.5 flex-shrink-0" />
                  <span className="text-gray-700">
                    {[profile.location.city, profile.location.region, profile.location.country].filter(Boolean).join(', ')}
                  </span>
                </div>
              )}
            </div>
          </div>
          
          {profile.links && Object.keys(profile.links).length > 0 && (
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="font-semibold text-gray-900 mb-4 flex items-center">
                <LinkIcon className="w-4 h-4 mr-2" /> Links
              </h3>
              <div className="space-y-2 text-sm">
                {Object.entries(profile.links).map(([key, url]: [string, any], idx) => (
                  <a key={idx} href={url} target="_blank" rel="noopener noreferrer" className="flex items-center text-brand-600 hover:underline capitalize break-all">
                    <ExternalLink className="w-3 h-3 mr-1.5 flex-shrink-0" /> {key}
                  </a>
                ))}
              </div>
            </div>
          )}

          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Skills</h3>
            <div className="flex flex-wrap gap-2">
              {(profile.skills || []).map((skill: any, i: number) => {
                // Support both string array and object array for backward compatibility
                const isObj = typeof skill === 'object' && skill !== null;
                const name = isObj ? skill.name : skill;
                const conf = isObj ? skill.confidence : null;
                const sources = isObj ? skill.sources : [];
                
                return (
                  <span key={i} className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm font-medium flex items-center gap-1 group relative cursor-default max-w-full">
                    <span className="truncate">{name}</span>
                    {isObj && (
                      <div className="relative flex items-center justify-center">
                        <Info className="w-3.5 h-3.5 text-gray-400 group-hover:text-brand-500 transition-colors" />
                        <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-max bg-gray-800 text-white text-xs rounded py-1 px-2 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
                          <div>Sources: {sources.join(', ') || 'Unknown'}</div>
                          {conf !== null && <div>Confidence: {(conf * 100).toFixed(0)}%</div>}
                          <div className="absolute top-full left-1/2 -translate-x-1/2 -mt-1 border-4 border-transparent border-t-gray-800"></div>
                        </div>
                      </div>
                    )}
                  </span>
                );
              })}
            </div>
          </div>
        </div>

        {/* Right Column */}
        <div className="space-y-6 md:col-span-2">
          {/* Experience */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="font-semibold text-gray-900 mb-4 text-lg">
              Experience {profile.years_experience != null && <span className="text-gray-500 font-normal text-base ml-1">({profile.years_experience} years total)</span>}
            </h3>
            <div className="space-y-6">
              {(profile.experience || []).map((exp: any, idx: number) => (
                <div key={idx} className="border-l-2 border-brand-200 pl-4 pb-1 relative">
                  <div className="absolute w-2 h-2 bg-brand-500 rounded-full -left-[5px] top-1.5 ring-4 ring-white"></div>
                  <div className="font-semibold text-gray-900 text-base">{exp.title}</div>
                  <div className="text-brand-600 font-medium text-sm">{exp.company}</div>
                  <div className="text-xs text-gray-500 mt-1 mb-2 font-medium">
                    {exp.start || 'Unknown'} — {exp.end || 'Present'}
                  </div>
                  {exp.summary && <p className="text-sm text-gray-700 leading-relaxed whitespace-normal break-words overflow-y-auto max-h-48 pr-2 custom-scrollbar">{exp.summary}</p>}
                </div>
              ))}
              {(!profile.experience || profile.experience.length === 0) && (
                <p className="text-gray-500 text-sm">No experience data available.</p>
              )}
            </div>
          </div>

          {/* Education */}
          {profile.education && profile.education.length > 0 && (
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="font-semibold text-gray-900 mb-4 text-lg">Education</h3>
              <div className="space-y-4">
                {profile.education.map((edu: any, idx: number) => (
                  <div key={idx} className="border-l-2 border-gray-200 pl-4 pb-1">
                    <div className="font-semibold text-gray-900">{edu.institution}</div>
                    <div className="text-gray-700 text-sm">{[edu.degree, edu.field].filter(Boolean).join(' in ')}</div>
                    {edu.end_year && <div className="text-xs text-gray-500 mt-1">Class of {edu.end_year}</div>}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Provenance */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="font-semibold text-gray-900 mb-4 text-lg">Data Provenance</h3>
            <div className="overflow-x-auto overflow-y-auto max-h-72 custom-scrollbar border border-gray-100 rounded-lg">
              <table className="w-full text-left text-sm">
                <thead className="bg-gray-50 text-gray-600 sticky top-0 z-10 shadow-sm">
                  <tr>
                    <th className="px-4 py-2 font-medium rounded-tl-lg">Field</th>
                    <th className="px-4 py-2 font-medium">Source</th>
                    <th className="px-4 py-2 font-medium rounded-tr-lg">Method</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {provenances.length > 0 ? provenances.map((p: any, idx: number) => (
                    <tr key={idx} className="hover:bg-gray-50">
                      <td className="px-4 py-3 font-medium text-gray-900">{p.field}</td>
                      <td className="px-4 py-3 text-gray-600 capitalize">
                        <span className={`inline-flex px-2 py-1 rounded-md text-xs font-medium 
                          ${p.source === 'linkedin' ? 'bg-blue-100 text-blue-800' : 
                            p.source === 'csv' ? 'bg-green-100 text-green-800' : 
                            p.source === 'resume' ? 'bg-purple-100 text-purple-800' : 'bg-gray-100 text-gray-800'}`}>
                          {p.source}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-gray-600 capitalize">{p.method.replace('_', ' ')}</td>
                    </tr>
                  )) : (
                    <tr>
                      <td colSpan={3} className="px-4 py-6 text-center text-gray-500 bg-gray-50/50">
                        No provenance data recorded for this candidate.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
