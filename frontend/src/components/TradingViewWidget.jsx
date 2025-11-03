import { useEffect, useRef } from 'react';
import PropTypes from 'prop-types';

const TradingViewWidget = ({ symbol }) => {
  const containerRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current) {
      return;
    }

    const script = document.createElement('script');
    script.src = 'https://s3.tradingview.com/external-embedding/embed-widget-mini-symbol-overview.js';
    script.type = 'text/javascript';
    script.async = true;
    script.innerHTML = JSON.stringify({
      symbol: symbol.toUpperCase(),
      width: '100%',
      height: 220,
      locale: 'en',
      dateRange: '3M',
      colorTheme: 'dark',
      trendLineColor: '#1976d2',
      underLineColor: 'rgba(33, 150, 243, 0.3)',
      isTransparent: true,
      autosize: true
    });

    containerRef.current.innerHTML = '';
    containerRef.current.appendChild(script);
  }, [symbol]);

  return <div className="tradingview-widget-container" ref={containerRef} />;
};

TradingViewWidget.propTypes = {
  symbol: PropTypes.string.isRequired
};

export default TradingViewWidget;
