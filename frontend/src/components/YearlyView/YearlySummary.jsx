import { useState, useEffect } from 'react';
import { getYearlySummary, getAvailableYears } from '../../services/api';
import { formatCurrency, formatMonthYear } from '../../utils/formatters';
import Charts from './Charts';
import IncomeInvestmentYearly from './IncomeInvestmentYearly';

const YearlySummary = () => {
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear());
  const [years, setYears] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadYears();
  }, []);

  useEffect(() => {
    if (selectedYear) {
      loadYearlySummary();
    }
  }, [selectedYear]);

  const loadYears = async () => {
    try {
      const response = await getAvailableYears();
      setYears(response.data.years);
      if (response.data.years.length > 0 && !response.data.years.includes(selectedYear)) {
        setSelectedYear(response.data.years[0]);
      }
    } catch (error) {
      console.error('Error loading years:', error);
    }
  };

  const loadYearlySummary = async () => {
    setLoading(true);
    try {
      const response = await getYearlySummary(selectedYear);
      setSummary(response.data);
    } catch (error) {
      console.error('Error loading yearly summary:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="card">
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading yearly summary...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Year Selector */}
      <div className="card">
        <div className="flex items-center justify-between">
          <h3 className="text-xl font-semibold">Yearly Summary</h3>
          <select
            value={selectedYear}
            onChange={(e) => setSelectedYear(parseInt(e.target.value))}
            className="input-field"
          >
            {years.map((year) => (
              <option key={year} value={year}>
                {year}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card bg-green-50">
          <p className="text-sm font-medium text-gray-600 mb-2">Total Inflow</p>
          <p className="text-2xl font-bold text-green-600">
            {formatCurrency(summary?.total_inflow || 0)}
          </p>
        </div>
        <div className="card bg-red-50">
          <p className="text-sm font-medium text-gray-600 mb-2">Total Outflow</p>
          <p className="text-2xl font-bold text-red-600">
            {formatCurrency(summary?.total_outflow || 0)}
          </p>
        </div>
        <div className="card bg-blue-50">
          <p className="text-sm font-medium text-gray-600 mb-2">Net Balance</p>
          <p
            className={`text-2xl font-bold ${
              (summary?.net_balance || 0) >= 0 ? 'text-green-600' : 'text-red-600'
            }`}
          >
            {formatCurrency(summary?.net_balance || 0)}
          </p>
        </div>
        <div className="card bg-purple-50">
          <p className="text-sm font-medium text-gray-600 mb-2">Transactions</p>
          <p className="text-2xl font-bold text-purple-600">
            {summary?.transaction_count || 0}
          </p>
        </div>
      </div>

      {/* Charts */}
      {summary && <Charts summary={summary} />}

      {/* Income & Investment Yearly Analysis */}
      <IncomeInvestmentYearly selectedYear={selectedYear} />

      {/* Top Recipients */}
      {summary?.top_recipients && summary.top_recipients.length > 0 && (
        <div className="card">
          <h4 className="font-semibold mb-4">Top 5 Recipients</h4>
          <div className="space-y-2">
            {summary.top_recipients.map((recipient, index) => (
              <div
                key={index}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <span className="font-medium">{recipient.name}</span>
                <span className="text-red-600 font-semibold">
                  {formatCurrency(recipient.amount)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Monthly Breakdown */}
      {summary?.monthly_breakdown && summary.monthly_breakdown.length > 0 && (
        <div className="card">
          <h4 className="font-semibold mb-4">Monthly Breakdown</h4>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-2 px-4 font-medium text-gray-700">
                    Month
                  </th>
                  <th className="text-right py-2 px-4 font-medium text-gray-700">
                    Inflow
                  </th>
                  <th className="text-right py-2 px-4 font-medium text-gray-700">
                    Outflow
                  </th>
                  <th className="text-right py-2 px-4 font-medium text-gray-700">
                    Net
                  </th>
                </tr>
              </thead>
              <tbody>
                {summary.monthly_breakdown.map((month) => (
                  <tr key={month.month} className="border-b hover:bg-gray-50">
                    <td className="py-2 px-4">
                      {formatMonthYear(month.year, month.month)}
                    </td>
                    <td className="text-right py-2 px-4 text-green-600 font-medium">
                      {formatCurrency(month.total_inflow)}
                    </td>
                    <td className="text-right py-2 px-4 text-red-600 font-medium">
                      {formatCurrency(month.total_outflow)}
                    </td>
                    <td
                      className={`text-right py-2 px-4 font-medium ${
                        month.net_balance >= 0 ? 'text-green-600' : 'text-red-600'
                      }`}
                    >
                      {formatCurrency(month.net_balance)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default YearlySummary;
