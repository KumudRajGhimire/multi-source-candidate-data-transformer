import { useState, useRef } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { FileText, FileJson, FileSpreadsheet, Link as LinkIcon, Mail, Play, Loader2, CheckCircle, XCircle } from 'lucide-react';

export default function UploadPage() {
  const [status, setStatus] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'bulk' | 'single'>('bulk');
  const [isProcessing, setIsProcessing] = useState(false);
  const [uploadCount, setUploadCount] = useState(0);
  const formRef = useRef<HTMLFormElement>(null);
  const navigate = useNavigate();
  const [uploadedBulkFiles, setUploadedBulkFiles] = useState<Record<string, string>>({});

  // Single Upload Form State
  const [email, setEmail] = useState('');
  const [linkedinUrl, setLinkedinUrl] = useState('');
  const [recruiterFile, setRecruiterFile] = useState<File | null>(null);
  const [resumeFile, setResumeFile] = useState<File | null>(null);

  const handleProcess = async () => {
    setIsProcessing(true);
    setStatus('Processing all uploaded candidates through the pipeline...');
    try {
      const res = await axios.post(`http://localhost:8000/api/process`);
      setStatus(`Success: ${res.data.message}`);
      setUploadCount(0);
      navigate('/candidates');
    } catch (err: any) {
      setStatus(`Error: ${err.response?.data?.detail || err.message}`);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleBulkUpload = async (e: React.ChangeEvent<HTMLInputElement>, type: string) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setStatus(`Uploading ${type} data...`);
    try {
      const res = await axios.post(`http://localhost:8000/api/upload/${type}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setStatus(`Success: ${res.data.message}`);
      setUploadCount(prev => prev + (res.data.count || 1));
      setUploadedBulkFiles(prev => ({ ...prev, [type]: file.name }));
    } catch (err: any) {
      setStatus(`Error: ${err.response?.data?.detail || err.message}`);
    }
    // Reset the input so the same file can be re-selected
    e.target.value = '';
  };

  const handleSingleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email) {
      setStatus("Error: Candidate Email is required.");
      return;
    }
    if (!recruiterFile && !linkedinUrl && !resumeFile) {
      setStatus("Error: At least one of Recruiter File, LinkedIn URL, or Resume PDF must be provided.");
      return;
    }

    const formData = new FormData();
    formData.append('email', email);
    if (recruiterFile) formData.append('recruiter_file', recruiterFile);
    if (linkedinUrl) formData.append('linkedin_url', linkedinUrl);
    if (resumeFile) formData.append('resume_file', resumeFile);

    setStatus('Processing single upload...');
    try {
      const res = await axios.post(`http://localhost:8000/api/upload/single`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setStatus(`Success: ${res.data.message}`);

      // If it returned a candidate ID, navigate to their details
      if (res.data.candidate_id) {
        navigate(`/candidates/${res.data.candidate_id}`);
      } else {
        setUploadCount(prev => prev + 1);
        setEmail('');
        setLinkedinUrl('');
        setRecruiterFile(null);
        setResumeFile(null);
        formRef.current?.reset();
      }
    } catch (err: any) {
      setStatus(`Error: ${err.response?.data?.detail || err.message}`);
    }
  };

  const bulkCards = [
    { title: 'Recruiter Data', desc: 'Upload Excel or CSV with candidate info (name, email, phone, company, title)', accept: '.csv,.xlsx,.xls', icon: FileSpreadsheet, type: 'recruiter' },
    { title: 'Resumes (ZIP)', desc: 'Upload ZIP archive containing PDF resumes named with candidate emails', accept: '.zip', icon: FileText, type: 'resumes' },
    { title: 'LinkedIn Profiles', desc: 'Upload Excel or CSV with LinkedIn profile URLs and emails', accept: '.csv,.xlsx,.xls', icon: FileJson, type: 'linkedin' },
  ];

  const statusType = status?.startsWith('Error') ? 'error' : status?.startsWith('Success') ? 'success' : 'info';

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <h1 className="text-3xl font-bold text-gray-900">Upload Data</h1>
        <div className="flex bg-gray-100 p-1 rounded-lg self-start">
          <button
            onClick={() => setActiveTab('bulk')}
            className={`px-4 py-2 text-sm font-medium rounded-md transition-colors ${activeTab === 'bulk' ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-900'
              }`}
          >
            Bulk Upload
          </button>
          <button
            onClick={() => setActiveTab('single')}
            className={`px-4 py-2 text-sm font-medium rounded-md transition-colors ${activeTab === 'single' ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-900'
              }`}
          >
            Single Upload
          </button>
        </div>
      </div>

      {status && (
        <div className={`p-4 rounded-lg flex items-start gap-3 ${statusType === 'error' ? 'bg-red-50 text-red-700 border border-red-200' :
          statusType === 'success' ? 'bg-green-50 text-green-700 border border-green-200' :
            'bg-blue-50 text-blue-700 border border-blue-200'
          }`}>
          {statusType === 'success' && <CheckCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />}
          {statusType === 'error' && <XCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />}
          {statusType === 'info' && <Loader2 className="w-5 h-5 mt-0.5 flex-shrink-0 animate-spin" />}
          <span>{status}</span>
        </div>
      )}

      {activeTab === 'bulk' && (
        <div className="grid md:grid-cols-3 gap-6">
          {bulkCards.map((card, idx) => (
            <div key={idx} className="bg-white rounded-xl border-2 border-dashed border-gray-300 p-8 flex flex-col items-center justify-center text-center hover:border-brand-500 transition-colors relative cursor-pointer group">
              <input
                type="file"
                accept={card.accept}
                onChange={(e) => handleBulkUpload(e, card.type)}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
              />
              <div className="bg-brand-50 p-4 rounded-full mb-4 group-hover:scale-110 transition-transform">
                <card.icon className="w-8 h-8 text-brand-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900">{card.title}</h3>
              <p className="text-sm text-gray-500 mt-2">{card.desc}</p>
              {uploadedBulkFiles[card.type] ? (
                <span className="mt-4 text-xs font-medium bg-green-100 text-green-700 px-3 py-1 rounded-full text-center truncate w-full max-w-[200px]">
                  Uploaded: {uploadedBulkFiles[card.type]}
                </span>
              ) : (
                <span className="mt-4 text-xs font-medium bg-gray-100 text-gray-600 px-3 py-1 rounded-full">
                  Accepts {card.accept}
                </span>
              )}
            </div>
          ))}
        </div>
      )}

      {activeTab === 'single' && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8 max-w-2xl mx-auto">
          <form ref={formRef} onSubmit={handleSingleSubmit} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Candidate Email (Required)</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Mail className="h-5 w-5 text-gray-400" />
                </div>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="pl-10 block w-full rounded-md border-gray-300 shadow-sm focus:border-brand-500 focus:ring-brand-500 py-2 px-3 border"
                  placeholder="jane.doe@example.com"
                  required
                />
              </div>
            </div>

            <div className="border-t border-gray-200 pt-6">
              <h4 className="text-sm font-medium text-gray-900 mb-4">Provide at least one of the following:</h4>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm text-gray-700 mb-1">Recruiter Data (CSV / Excel)</label>
                  <input
                    type="file"
                    accept=".csv,.xlsx,.xls"
                    onChange={(e) => setRecruiterFile(e.target.files?.[0] || null)}
                    className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-brand-50 file:text-brand-700 hover:file:bg-brand-100 border border-gray-300 rounded-md"
                  />
                </div>

                <div>
                  <label className="block text-sm text-gray-700 mb-1">LinkedIn Profile URL</label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                      <LinkIcon className="h-5 w-5 text-gray-400" />
                    </div>
                    <input
                      type="url"
                      value={linkedinUrl}
                      onChange={(e) => setLinkedinUrl(e.target.value)}
                      className="pl-10 block w-full rounded-md border-gray-300 shadow-sm focus:border-brand-500 focus:ring-brand-500 py-2 px-3 border"
                      placeholder="https://linkedin.com/in/janedoe"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm text-gray-700 mb-1">Resume (PDF)</label>
                  <input
                    type="file"
                    accept=".pdf"
                    onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
                    className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-brand-50 file:text-brand-700 hover:file:bg-brand-100 border border-gray-300 rounded-md"
                  />
                </div>
              </div>
            </div>

            <div className="pt-4 flex justify-end">
              <button
                type="submit"
                className="bg-blue-200 text-black px-6 py-2.5 rounded-md hover:bg-brand-700 font-medium transition-colors"
              >
                Upload Candidate
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Start Processing — prominent CTA at the bottom */}
      {activeTab === 'bulk' && (
        <div className="bg-gradient-to-r from-brand-50 to-indigo-50 rounded-xl border border-brand-200 p-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Ready to process?</h3>
            <p className="text-sm text-gray-600 mt-1">
              {uploadCount > 0
                ? `You have uploaded data for ${uploadCount} candidate(s). Click to run the pipeline.`
                : 'Upload candidate data above, then click to run the processing pipeline.'}
            </p>
          </div>
          <button
            onClick={handleProcess}
            disabled={isProcessing}
            className={`inline-flex items-center gap-2 px-6 py-3 text-sm font-semibold rounded-lg transition-all shadow-md ${isProcessing
              ? 'bg-gray-400 text-black cursor-not-allowed'
              : 'bg-brand-600 text-black hover:bg-brand-700 hover:shadow-lg active:scale-95'
              }`}
          >
            {isProcessing ? (
              <><Loader2 className="w-5 h-5 animate-spin" /> Processing...</>
            ) : (
              <><Play className="w-5 h-5" /> Start Processing</>
            )}
          </button>
        </div>
      )}
    </div>
  );
}
