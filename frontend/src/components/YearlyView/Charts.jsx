import { useNavigate } from 'react-router-dom';
import { formatCurrency } from '../../utils/formatters';
import { ShoppingCart, ExternalLink } from 'lucide-react';

const Charts = ({ summary }) => {
  const navigate = useNavigate();

  // Prepare category data
  const categoryData = summary.top_categories || [];

  const handleViewCategoryTransactions = (categoryName) => {
    // Navigate to transactions page with category filter
    navigate('/transactions', {
      state: {
        filterByCategory: categoryName
      }
    });
  };

  const COLORS = [
    { bg: 'bg-blue-50', text: 'text-blue-700', border: 'border-blue-200' },
    { bg: 'bg-red-50', text: 'text-red-700', border: 'border-red-200' },
    { bg: 'bg-green-50', text: 'text-green-700', border: 'border-green-200' },
    { bg: 'bg-orange-50', text: 'text-orange-700', border: 'border-orange-200' },
    { bg: 'bg-purple-50', text: 'text-purple-700', border: 'border-purple-200' },
  ];

  return (
    <div className="space-y-6">
      {/* Category Distribution - Card Blocks */}
      {categoryData.length > 0 && (
        <div className="card">
          <h4 className="font-semibold mb-4">Top Spending Categories</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {categoryData.map((category, index) => {
              const colorScheme = COLORS[index % COLORS.length];
              return (
                <div
                  key={index}
                  className={`p-4 rounded-lg border ${colorScheme.bg} ${colorScheme.border}`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <div className={`p-2 rounded-full ${colorScheme.bg}`}>
                        <ShoppingCart size={18} className={colorScheme.text} />
                      </div>
                      <h5 className="font-medium text-gray-900">{category.name}</h5>
                    </div>
                  </div>
                  <p className={`text-2xl font-bold ${colorScheme.text}`}>
                    {formatCurrency(category.amount)}
                  </p>
                  <p className="text-xs text-gray-600 mt-1">
                    {category.transaction_count} transaction{category.transaction_count !== 1 ? 's' : ''}
                  </p>
                  <button
                    onClick={() => handleViewCategoryTransactions(category.name)}
                    className={`mt-3 text-sm ${colorScheme.text} hover:underline flex items-center gap-1`}
                  >
                    <ExternalLink size={14} />
                    View Transactions
                  </button>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};

export default Charts;
