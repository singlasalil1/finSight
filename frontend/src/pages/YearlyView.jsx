import Header from '../components/Layout/Header';
import YearlySummary from '../components/YearlyView/YearlySummary';

const YearlyView = () => {
  return (
    <div className="flex-1 overflow-auto">
      <Header
        title="Yearly Analysis"
        subtitle="Comprehensive yearly financial overview with trends"
      />

      <div className="p-8">
        <YearlySummary />
      </div>
    </div>
  );
};

export default YearlyView;
