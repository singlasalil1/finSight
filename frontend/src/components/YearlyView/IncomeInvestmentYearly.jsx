import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { DollarSign, TrendingUp, ExternalLink } from 'lucide-react';
import { formatCurrency } from '../../utils/formatters';
import api from '../../services/api';

const IncomeInvestmentYearly = ({ selectedYear }) => {
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [filteredData, setFilteredData] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  useEffect(() => {
    if (data && selectedYear) {
      filterByYear();
    }
  }, [data, selectedYear]);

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

  const filterByYear = () => {
    if (!data) return;

    const filterCategories = (categories) => {
      return categories.map(category => {
        // Find the yearly breakdown for the selected year
        const yearData = category.yearly_breakdown?.find(y => y.year === selectedYear);

        if (!yearData) {
          return null; // Skip this category if no data for selected year
        }

        return {
          ...category,
          total_amount: yearData.total_amount,
          transaction_count: yearData.transaction_count,
          transaction_ids: yearData.transaction_ids || [], // Use year-specific transaction IDs
          yearly_breakdown: [yearData] // Show only selected year
        };
      }).filter(Boolean); // Remove null entries
    };

    const filtered = {
      income: {
        total: data.income.categories
          .map(c => c.yearly_breakdown?.find(y => y.year === selectedYear)?.total_amount || 0)
          .reduce((sum, val) => sum + val, 0),
        categories: filterCategories(data.income.categories),
        category_count: data.income.category_count
      },
      investments: {
        total: data.investments.categories
          .map(c => c.yearly_breakdown?.find(y => y.year === selectedYear)?.total_amount || 0)
          .reduce((sum, val) => sum + val, 0),
        categories: filterCategories(data.investments.categories),
        category_count: data.investments.category_count
      }
    };

    setFilteredData(filtered);
  };

  const handleViewTransactions = (transactionIds) => {
    navigate('/transactions', {
      state: {
        filterByIds: transactionIds
      }
    });
  };

  if (loading) {
    return (
      <div className="card">
        <div className="text-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-2 text-sm text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  if (!filteredData) {
    return null;
  }

  return (
    <div className="space-y-6">
      <div className="card">
        <h3 className="text-xl font-semibold mb-4">Income & Investment Analysis ({selectedYear})</h3>
        <p className="text-sm text-gray-600 mb-6">
          Breakdown of income and investments for the year {selectedYear}
        </p>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Income Section */}
          <div>
            <div className="flex items-center gap-3 mb-4">
              <div className="bg-green-100 p-2 rounded-full">
                <DollarSign className="text-green-600" size={20} />
              </div>
              <div>
                <p className="text-sm text-gray-600">Total Income ({selectedYear})</p>
                <p className="text-xl font-bold text-green-600">
                  {formatCurrency(filteredData.income.total)}
                </p>
              </div>
            </div>

            {filteredData.income.categories.length === 0 ? (
              <div className="text-center py-8 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-500">No income data for {selectedYear}</p>
                <a
                  href="/settings"
                  className="text-sm text-blue-600 hover:underline mt-2 inline-block"
                >
                  Configure Income Sources →
                </a>
              </div>
            ) : (
              <div className="space-y-4">
                {filteredData.income.categories.map((category, idx) => (
                  <div key={idx} className="bg-green-50 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-3">
                      <div>
                        <h4 className="font-semibold text-gray-900">{category.category_name}</h4>
                        <p className="text-xs text-gray-600 mt-1">
                          {category.transaction_count} transactions
                        </p>
                      </div>
                      <p className="text-lg font-bold text-green-600">
                        {formatCurrency(category.total_amount)}
                      </p>
                    </div>


                    <button
                      onClick={() => handleViewTransactions(category.transaction_ids)}
                      className="mt-3 text-sm text-green-700 hover:text-green-900 flex items-center gap-1"
                    >
                      <ExternalLink size={14} />
                      View All Transactions
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Investment Section */}
          <div>
            <div className="flex items-center gap-3 mb-4">
              <div className="bg-blue-100 p-2 rounded-full">
                <TrendingUp className="text-blue-600" size={20} />
              </div>
              <div>
                <p className="text-sm text-gray-600">Total Investments ({selectedYear})</p>
                <p className="text-xl font-bold text-blue-600">
                  {formatCurrency(filteredData.investments.total)}
                </p>
              </div>
            </div>

            {filteredData.investments.categories.length === 0 ? (
              <div className="text-center py-8 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-500">No investment data for {selectedYear}</p>
                <a
                  href="/settings"
                  className="text-sm text-blue-600 hover:underline mt-2 inline-block"
                >
                  Configure Investment Platforms →
                </a>
              </div>
            ) : (
              <div className="space-y-4">
                {filteredData.investments.categories.map((category, idx) => (
                  <div key={idx} className="bg-blue-50 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-3">
                      <div>
                        <h4 className="font-semibold text-gray-900">{category.category_name}</h4>
                        <p className="text-xs text-gray-600 mt-1">
                          {category.transaction_count} transactions
                        </p>
                      </div>
                      <p className="text-lg font-bold text-blue-600">
                        {formatCurrency(category.total_amount)}
                      </p>
                    </div>


                    <button
                      onClick={() => handleViewTransactions(category.transaction_ids)}
                      className="mt-3 text-sm text-blue-700 hover:text-blue-900 flex items-center gap-1"
                    >
                      <ExternalLink size={14} />
                      View All Transactions
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default IncomeInvestmentYearly;
