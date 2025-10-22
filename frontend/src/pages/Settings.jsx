import { useState, useEffect } from 'react';
import { Plus, Edit2, Trash2, Save, X, DollarSign, TrendingUp } from 'lucide-react';
import api from '../services/api';

const Settings = () => {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState(null);
  const [showAddForm, setShowAddForm] = useState(false);
  const [selectedType, setSelectedType] = useState('INCOME');

  const [formData, setFormData] = useState({
    name: '',
    keywords: '',
    type: 'INCOME',
    color: '#10B981'
  });

  useEffect(() => {
    fetchCategories();
  }, []);

  const fetchCategories = async () => {
    try {
      const response = await api.get('/categories');
      setCategories(response.data.categories);
    } catch (error) {
      console.error('Error fetching categories:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAddCategory = async (e) => {
    e.preventDefault();

    try {
      const keywords = formData.keywords.split(',').map(k => k.trim()).filter(k => k);

      await api.post('/categories', {
        name: formData.name,
        keywords: keywords,
        type: formData.type,
        color: formData.color
      });

      await fetchCategories();
      setShowAddForm(false);
      setFormData({
        name: '',
        keywords: '',
        type: 'INCOME',
        color: '#10B981'
      });
    } catch (error) {
      console.error('Error adding category:', error);
      alert(error.response?.data?.detail || 'Failed to add category');
    }
  };

  const handleUpdateCategory = async (id) => {
    try {
      const category = categories.find(c => c.id === id);
      const keywords = typeof category.keywords === 'string'
        ? category.keywords.split(',').map(k => k.trim()).filter(k => k)
        : category.keywords;

      await api.patch(`/categories/${id}`, {
        name: category.name,
        keywords: keywords,
        type: category.type,
        color: category.color
      });

      await fetchCategories();
      setEditingId(null);
    } catch (error) {
      console.error('Error updating category:', error);
      alert(error.response?.data?.detail || 'Failed to update category');
    }
  };

  const handleDeleteCategory = async (id) => {
    if (!confirm('Are you sure you want to delete this category?')) {
      return;
    }

    try {
      await api.delete(`/categories/${id}`);
      await fetchCategories();
    } catch (error) {
      console.error('Error deleting category:', error);
    }
  };

  const updateCategoryField = (id, field, value) => {
    setCategories(categories.map(c =>
      c.id === id ? { ...c, [field]: value } : c
    ));
  };

  const filteredCategories = categories.filter(c => c.type === selectedType);

  if (loading) {
    return (
      <div className="card">
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="card">
        <h2 className="text-2xl font-bold mb-6">Income & Investment Settings</h2>

        <p className="text-gray-600 mb-6">
          Define your income sources (salary, freelance work) and investment platforms (Groww, Zerodha)
          with keywords to automatically categorize transactions.
        </p>

        {/* Type Selector */}
        <div className="flex gap-4 mb-6">
          <button
            onClick={() => setSelectedType('INCOME')}
            className={`flex items-center gap-2 px-6 py-3 rounded-lg font-medium transition-all ${
              selectedType === 'INCOME'
                ? 'bg-green-100 text-green-700 border-2 border-green-500'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            <DollarSign size={20} />
            Income Sources
          </button>
          <button
            onClick={() => setSelectedType('INVESTMENT')}
            className={`flex items-center gap-2 px-6 py-3 rounded-lg font-medium transition-all ${
              selectedType === 'INVESTMENT'
                ? 'bg-blue-100 text-blue-700 border-2 border-blue-500'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            <TrendingUp size={20} />
            Investment Platforms
          </button>
        </div>

        {/* Add New Button */}
        {!showAddForm && (
          <button
            onClick={() => {
              setShowAddForm(true);
              setFormData({ ...formData, type: selectedType });
            }}
            className="btn-primary mb-6 flex items-center gap-2"
          >
            <Plus size={18} />
            Add {selectedType === 'INCOME' ? 'Income Source' : 'Investment Platform'}
          </button>
        )}

        {/* Add Form */}
        {showAddForm && (
          <form onSubmit={handleAddCategory} className="bg-gray-50 p-4 rounded-lg mb-6">
            <h3 className="font-semibold mb-4">
              Add New {selectedType === 'INCOME' ? 'Income Source' : 'Investment Platform'}
            </h3>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Name *
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="e.g., Invader Technologies or Groww"
                  className="input-field w-full"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Keywords (comma-separated) *
                </label>
                <input
                  type="text"
                  value={formData.keywords}
                  onChange={(e) => setFormData({ ...formData, keywords: e.target.value })}
                  placeholder="e.g., invader, salary, payroll"
                  className="input-field w-full"
                  required
                />
                <p className="text-xs text-gray-500 mt-1">
                  Keywords help match transactions. Add multiple keywords separated by commas.
                </p>
              </div>

              <div className="flex gap-2">
                <button type="submit" className="btn-primary flex items-center gap-2">
                  <Save size={18} />
                  Save
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setShowAddForm(false);
                    setFormData({ name: '', keywords: '', type: selectedType, color: '#10B981' });
                  }}
                  className="btn-secondary flex items-center gap-2"
                >
                  <X size={18} />
                  Cancel
                </button>
              </div>
            </div>
          </form>
        )}

        {/* Categories List */}
        <div className="space-y-3">
          <h3 className="font-semibold text-lg mb-3">
            {selectedType === 'INCOME' ? 'Income Sources' : 'Investment Platforms'}
            ({filteredCategories.length})
          </h3>

          {filteredCategories.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <p>No {selectedType.toLowerCase()} categories defined yet.</p>
              <p className="text-sm mt-2">Click "Add" button above to create one.</p>
            </div>
          ) : (
            filteredCategories.map((category) => (
              <div
                key={category.id}
                className="border border-gray-200 rounded-lg p-4 hover:border-gray-300 transition-all"
              >
                {editingId === category.id ? (
                  // Edit Mode
                  <div className="space-y-3">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Name
                      </label>
                      <input
                        type="text"
                        value={category.name}
                        onChange={(e) => updateCategoryField(category.id, 'name', e.target.value)}
                        className="input-field w-full"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Keywords
                      </label>
                      <input
                        type="text"
                        value={Array.isArray(category.keywords) ? category.keywords.join(', ') : category.keywords}
                        onChange={(e) => updateCategoryField(category.id, 'keywords', e.target.value)}
                        className="input-field w-full"
                      />
                    </div>

                    <div className="flex gap-2">
                      <button
                        onClick={() => handleUpdateCategory(category.id)}
                        className="btn-primary flex items-center gap-2 text-sm"
                      >
                        <Save size={16} />
                        Save
                      </button>
                      <button
                        onClick={() => setEditingId(null)}
                        className="btn-secondary flex items-center gap-2 text-sm"
                      >
                        <X size={16} />
                        Cancel
                      </button>
                    </div>
                  </div>
                ) : (
                  // View Mode
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h4 className="font-semibold text-gray-900">{category.name}</h4>
                      <div className="mt-2">
                        <p className="text-sm text-gray-600 mb-1">Keywords:</p>
                        <div className="flex flex-wrap gap-2">
                          {(Array.isArray(category.keywords) ? category.keywords : []).map((keyword, idx) => (
                            <span
                              key={idx}
                              className="px-2 py-1 bg-blue-50 text-blue-700 text-xs rounded-full"
                            >
                              {keyword}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="flex gap-2 ml-4">
                      <button
                        onClick={() => setEditingId(category.id)}
                        className="p-2 text-blue-600 hover:bg-blue-50 rounded transition-colors"
                        title="Edit"
                      >
                        <Edit2 size={18} />
                      </button>
                      <button
                        onClick={() => handleDeleteCategory(category.id)}
                        className="p-2 text-red-600 hover:bg-red-50 rounded transition-colors"
                        title="Delete"
                      >
                        <Trash2 size={18} />
                      </button>
                    </div>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default Settings;
