import { useState, useEffect } from 'react';
import axios from 'axios';
import { Save, Loader2, CheckCircle, XCircle } from 'lucide-react';

interface FieldConfig {
  path: string;
  from: string;
  type: string;
  required?: boolean;
  enabled?: boolean;
}

interface PipelineConfig {
  fields: FieldConfig[];
  include_confidence: boolean;
  include_provenance: boolean;
  on_missing: string;
}

export default function SettingsPage() {
  const [config, setConfig] = useState<PipelineConfig | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [status, setStatus] = useState<{ type: 'success' | 'error'; message: string } | null>(null);

  useEffect(() => {
    fetchConfig();
  }, []);

  const fetchConfig = async () => {
    try {
      const res = await axios.get('http://localhost:8000/api/config');
      // Ensure all fields have an enabled property
      const fetchedConfig = res.data;
      if (fetchedConfig.fields) {
        fetchedConfig.fields = fetchedConfig.fields.map((f: FieldConfig) => ({
          ...f,
          enabled: f.enabled !== false // Default to true if undefined
        }));
      }
      setConfig(fetchedConfig);
    } catch (err: any) {
      setStatus({ type: 'error', message: 'Failed to load configuration' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSave = async () => {
    if (!config) return;
    setIsSaving(true);
    setStatus(null);
    try {
      await axios.post('http://localhost:8000/api/config', config);
      setStatus({ type: 'success', message: 'Configuration saved successfully. Future pipeline runs will use these settings.' });
      
      // Auto-dismiss success message
      setTimeout(() => setStatus(null), 5000);
    } catch (err: any) {
      setStatus({ type: 'error', message: 'Failed to save configuration' });
    } finally {
      setIsSaving(false);
    }
  };

  const toggleField = (index: number) => {
    if (!config) return;
    const newFields = [...config.fields];
    newFields[index].enabled = !newFields[index].enabled;
    setConfig({ ...config, fields: newFields });
  };

  const toggleGlobal = (key: 'include_confidence' | 'include_provenance') => {
    if (!config) return;
    setConfig({ ...config, [key]: !config[key] });
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-brand-600" />
      </div>
    );
  }

  if (!config) {
    return <div className="text-red-500 text-center mt-10">Error loading configuration.</div>;
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8 pb-12">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Pipeline Settings</h1>
          <p className="text-gray-500 mt-2">Configure which fields and metadata are included in the final output.</p>
        </div>
        <button
          onClick={handleSave}
          disabled={isSaving}
          className={`inline-flex items-center gap-2 px-6 py-2.5 rounded-lg text-sm font-semibold transition-all shadow-sm ${
            isSaving
              ? 'bg-brand-400 text-black cursor-not-allowed'
              : 'bg-brand-600 text-black hover:bg-brand-700 hover:shadow-md'
          }`}
        >
          {isSaving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
          {isSaving ? 'Saving...' : 'Save Configuration'}
        </button>
      </div>

      {status && (
        <div className={`p-4 rounded-lg flex items-start gap-3 border ${
          status.type === 'success' ? 'bg-green-50 text-green-700 border-green-200' : 'bg-red-50 text-red-700 border-red-200'
        }`}>
          {status.type === 'success' ? <CheckCircle className="w-5 h-5 mt-0.5 flex-shrink-0" /> : <XCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />}
          <span>{status.message}</span>
        </div>
      )}

      {/* Global Settings */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="px-6 py-5 border-b border-gray-200 bg-gray-50">
          <h2 className="text-lg font-semibold text-gray-900">Global Metadata Options</h2>
        </div>
        <div className="p-6 space-y-6">
          
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-md font-medium text-gray-900">Include Confidence Scores</h3>
              <p className="text-sm text-gray-500 mt-1">Append confidence metrics (0.0 to 1.0) for parsed fields.</p>
            </div>
            <button 
              onClick={() => toggleGlobal('include_confidence')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-black transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 ${config.include_confidence ? 'bg-green-500' : 'bg-red-500'}`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow-md ring-0 transition duration-200 ease-in-out ${config.include_confidence ? 'translate-x-5' : 'translate-x-0'}`} />
            </button>
          </div>

          <div className="border-t border-gray-100 pt-6 flex items-center justify-between">
            <div>
              <h3 className="text-md font-medium text-gray-900">Include Provenance</h3>
              <p className="text-sm text-gray-500 mt-1">Include the source file and method that produced the data.</p>
            </div>
            <button 
              onClick={() => toggleGlobal('include_provenance')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-black transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 ${config.include_provenance ? 'bg-green-500' : 'bg-red-500'}`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow-md ring-0 transition duration-200 ease-in-out ${config.include_provenance ? 'translate-x-5' : 'translate-x-0'}`} />
            </button>
          </div>

        </div>
      </div>

      {/* Field Level Settings */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="px-6 py-5 border-b border-gray-200 bg-gray-50 flex justify-between items-center">
          <h2 className="text-lg font-semibold text-gray-900">Exported Fields</h2>
          <span className="text-sm text-gray-500">Toggle which fields are mapped to the final JSON</span>
        </div>
        
        <div className="divide-y divide-gray-100">
          {config.fields.map((field, index) => (
            <div key={index} className={`p-4 sm:px-6 flex items-center justify-between transition-colors ${field.enabled ? 'bg-white hover:bg-gray-50' : 'bg-gray-50 opacity-75'}`}>
              <div className="flex flex-col sm:flex-row sm:items-center gap-2 sm:gap-6 w-full pr-4">
                <div className="w-48 font-medium text-gray-900">
                  {field.path}
                  {field.required && <span className="ml-2 text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded-full">Required</span>}
                </div>
                <div className="text-sm text-gray-500 flex gap-4">
                  <span className="bg-gray-100 px-2 py-1 rounded text-xs font-mono">Source: {field.from}</span>
                  <span className="bg-gray-100 px-2 py-1 rounded text-xs font-mono">Type: {field.type}</span>
                </div>
              </div>
              
              <button 
                onClick={() => toggleField(index)}
                disabled={field.required}
                className={`relative inline-flex h-6 w-11 flex-shrink-0 rounded-full border-2 border-black transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 ${
                  field.enabled ? 'bg-green-500' : 'bg-red-500'
                } ${field.required ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
                title={field.required ? "Required fields cannot be disabled" : "Toggle field"}
              >
                <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow-md ring-0 transition duration-200 ease-in-out ${field.enabled ? 'translate-x-5' : 'translate-x-0'}`} />
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
