import { TrendingUp, TrendingDown, DollarSign, Activity } from 'lucide-react';
import { formatCurrency } from '../../utils/formatters';

const SummaryCards = ({ summary }) => {
  const cards = [
    {
      title: 'Total Inflow',
      value: summary?.total_inflow || 0,
      icon: TrendingUp,
      color: 'green',
    },
    {
      title: 'Total Outflow',
      value: summary?.total_outflow || 0,
      icon: TrendingDown,
      color: 'red',
    },
    {
      title: 'Net Balance',
      value: summary?.net_balance || 0,
      icon: DollarSign,
      color: 'blue',
    },
    {
      title: 'Transactions',
      value: summary?.total_transactions || 0,
      icon: Activity,
      color: 'purple',
      isCount: true,
    },
  ];

  const colorClasses = {
    green: 'bg-green-50 text-green-600',
    red: 'bg-red-50 text-red-600',
    blue: 'bg-blue-50 text-blue-600',
    purple: 'bg-purple-50 text-purple-600',
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {cards.map((card) => {
        const Icon = card.icon;
        return (
          <div key={card.title} className="card">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm font-medium text-gray-600">{card.title}</p>
              <div className={`p-2 rounded-lg ${colorClasses[card.color]}`}>
                <Icon size={20} />
              </div>
            </div>
            <p className="text-2xl font-bold text-gray-900">
              {card.isCount ? card.value.toLocaleString() : formatCurrency(card.value)}
            </p>
          </div>
        );
      })}
    </div>
  );
};

export default SummaryCards;
