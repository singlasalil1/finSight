import { useState, useEffect } from 'react';
import { getPersonDetail } from '../../services/api';
import { formatCurrency, formatDate } from '../../utils/formatters';
import { ArrowUpCircle, ArrowDownCircle } from 'lucide-react';

const PersonDetail = ({ personName }) => {
  const [person, setPerson] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPersonDetail();
  }, [personName]);

  const loadPersonDetail = async () => {
    setLoading(true);
    try {
      const response = await getPersonDetail(personName);
      setPerson(response.data);
    } catch (error) {
      console.error('Error loading person detail:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="card">
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
        </div>
      </div>
    );
  }

  if (!person) {
    return (
      <div className="card">
        <p className="text-center text-gray-600">Person not found</p>
      </div>
    );
  }

  return (
    <div className="card">
      <h3 className="text-xl font-semibold mb-4">{person.name}</h3>

      {/* Summary */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-red-50 p-4 rounded-lg">
          <p className="text-sm text-gray-600 mb-1">Total Given</p>
          <p className="text-xl font-bold text-red-600">
            {formatCurrency(person.total_given)}
          </p>
        </div>
        <div className="bg-green-50 p-4 rounded-lg">
          <p className="text-sm text-gray-600 mb-1">Total Received</p>
          <p className="text-xl font-bold text-green-600">
            {formatCurrency(person.total_received)}
          </p>
        </div>
        <div
          className={`p-4 rounded-lg ${
            person.net_balance >= 0 ? 'bg-green-50' : 'bg-red-50'
          }`}
        >
          <p className="text-sm text-gray-600 mb-1">Net Balance</p>
          <p
            className={`text-xl font-bold ${
              person.net_balance >= 0 ? 'text-green-600' : 'text-red-600'
            }`}
          >
            {formatCurrency(person.net_balance)}
          </p>
        </div>
      </div>

      {/* Recent Transactions */}
      <div>
        <h4 className="font-semibold mb-3">Recent Transactions</h4>
        <div className="space-y-2">
          {person.recent_transactions?.map((transaction) => (
            <div
              key={transaction.id}
              className="p-3 border border-gray-200 rounded-lg hover:bg-gray-50"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <p className="text-sm text-gray-900 mb-1">
                    {transaction.description.length > 50
                      ? transaction.description.substring(0, 50) + '...'
                      : transaction.description}
                  </p>
                  <p className="text-xs text-gray-500">
                    {formatDate(transaction.date)}
                  </p>
                </div>
                <div className="flex items-center space-x-2">
                  {transaction.type === 'credit' ? (
                    <ArrowUpCircle size={16} className="text-green-500" />
                  ) : (
                    <ArrowDownCircle size={16} className="text-red-500" />
                  )}
                  <span
                    className={`font-medium text-sm ${
                      transaction.type === 'credit'
                        ? 'text-green-600'
                        : 'text-red-600'
                    }`}
                  >
                    {formatCurrency(transaction.amount)}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default PersonDetail;
