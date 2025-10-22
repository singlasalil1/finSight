import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { DollarSign, TrendingUp, ChevronDown, ChevronUp, ExternalLink } from 'lucide-react';
import { formatCurrency } from '../../utils/formatters';
import api from '../../services/api';

const IncomeInvestmentCards = () => {
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [expandedIncome, setExpandedIncome] = useState(false);
  const [expandedInvestment, setExpandedInvestment] = useState(false);

  const handleViewTransactions = (transactionIds) => {
    // Navigate to transactions page with filter
    navigate('/transactions', {
      state: {
        filterByIds: transactionIds
      }
    });
  };

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const response = await api.get('/analytics/income-investments');
      setData(response.data);
    } catch (error) {
      console.error('Error fetching income/investment data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card animate-pulse">
          <div className="h-24 bg-gray-200 rounded"></div>
        </div>
        <div className="card animate-pulse">
          <div className="h-24 bg-gray-200 rounded"></div>
        </div>
      </div>
    );
  }

  if (!data) {
    return null;
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      {/* Income Card */}
      <div className="card hover:shadow-lg transition-shadow">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="bg-green-100 p-3 rounded-full">
              <DollarSign className="text-green-600" size={24} />
            </div>
            <div>
              <p className="text-sm text-gray-600">Total Income</p>
              <p className="text-2xl font-bold text-green-600">
                {formatCurrency(data.income.total)}
              </p>
            </div>
          </div>
          {data.income.category_count > 0 && (
            <button
              onClick={() => setExpandedIncome(!expandedIncome)}
              className="p-2 hover:bg-gray-100 rounded-full transition-colors"
            >
              {expandedIncome ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
            </button>
          )}
        </div>

        <div className="mt-4 text-sm text-gray-600">
          {data.income.category_count} income source{data.income.category_count !== 1 ? 's' : ''} configured
        </div>

        {/* Expanded View */}
        {expandedIncome && data.income.categories.length > 0 && (
          <div className="mt-4 pt-4 border-t border-gray-200 space-y-4">
            {data.income.categories.map((category, idx) => (
              <div key={idx} className="border-b border-gray-100 pb-4 last:border-b-0">
                <div className="flex justify-between items-center">
                  <div>
                    <p className="font-medium text-gray-900">{category.category_name}</p>
                    <p className="text-xs text-gray-500">
                      {category.transaction_count} transaction{category.transaction_count !== 1 ? 's' : ''}
                    </p>
                  </div>
                  <p className="font-semibold text-green-600">
                    {formatCurrency(category.total_amount)}
                  </p>
                </div>

                {/* Yearly Breakdown */}
                {category.yearly_breakdown && category.yearly_breakdown.length > 0 && (
                  <div className="mt-3 pl-4 space-y-1">
                    <p className="text-xs font-medium text-gray-600 mb-2">Year-wise:</p>
                    {category.yearly_breakdown.map((year, yearIdx) => (
                      <div key={yearIdx} className="flex justify-between text-xs text-gray-700">
                        <span>{year.year} ({year.transaction_count} txn{year.transaction_count !== 1 ? 's' : ''})</span>
                        <span className="font-medium text-green-600">
                          {formatCurrency(year.total_amount)}
                        </span>
                      </div>
                    ))}
                  </div>
                )}

                <button
                  onClick={() => handleViewTransactions(category.transaction_ids)}
                  className="mt-2 text-sm text-blue-600 hover:text-blue-800 flex items-center gap-1"
                >
                  <ExternalLink size={14} />
                  View Transactions
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Investment Card */}
      <div className="card hover:shadow-lg transition-shadow">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="bg-blue-100 p-3 rounded-full">
              <TrendingUp className="text-blue-600" size={24} />
            </div>
            <div>
              <p className="text-sm text-gray-600">Total Investments</p>
              <p className="text-2xl font-bold text-blue-600">
                {formatCurrency(data.investments.total)}
              </p>
            </div>
          </div>
          {data.investments.category_count > 0 && (
            <button
              onClick={() => setExpandedInvestment(!expandedInvestment)}
              className="p-2 hover:bg-gray-100 rounded-full transition-colors"
            >
              {expandedInvestment ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
            </button>
          )}
        </div>

        <div className="mt-4 text-sm text-gray-600">
          {data.investments.category_count} investment platform{data.investments.category_count !== 1 ? 's' : ''} configured
        </div>

        {/* Expanded View */}
        {expandedInvestment && data.investments.categories.length > 0 && (
          <div className="mt-4 pt-4 border-t border-gray-200 space-y-4">
            {data.investments.categories.map((category, idx) => (
              <div key={idx} className="border-b border-gray-100 pb-4 last:border-b-0">
                <div className="flex justify-between items-center">
                  <div>
                    <p className="font-medium text-gray-900">{category.category_name}</p>
                    <p className="text-xs text-gray-500">
                      {category.transaction_count} transaction{category.transaction_count !== 1 ? 's' : ''}
                    </p>
                  </div>
                  <p className="font-semibold text-blue-600">
                    {formatCurrency(category.total_amount)}
                  </p>
                </div>

                {/* Yearly Breakdown */}
                {category.yearly_breakdown && category.yearly_breakdown.length > 0 && (
                  <div className="mt-3 pl-4 space-y-1">
                    <p className="text-xs font-medium text-gray-600 mb-2">Year-wise:</p>
                    {category.yearly_breakdown.map((year, yearIdx) => (
                      <div key={yearIdx} className="flex justify-between text-xs text-gray-700">
                        <span>{year.year} ({year.transaction_count} txn{year.transaction_count !== 1 ? 's' : ''})</span>
                        <span className="font-medium text-blue-600">
                          {formatCurrency(year.total_amount)}
                        </span>
                      </div>
                    ))}
                  </div>
                )}

                <button
                  onClick={() => handleViewTransactions(category.transaction_ids)}
                  className="mt-2 text-sm text-blue-600 hover:text-blue-800 flex items-center gap-1"
                >
                  <ExternalLink size={14} />
                  View Transactions
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default IncomeInvestmentCards;
