//+------------------------------------------------------------------+
//|                                           Professional_EA.mq5   |
//|                         Mt5-Lab Professional Trading Suite      |
//|                    https://github.com/USER/Mt5-Lab              |
//+------------------------------------------------------------------+
#property copyright "Mt5-Lab Professional Trading Suite"
#property link      "https://github.com/USER/Mt5-Lab"
#property version   "1.00"
#property strict

//--- Input Parameters
//=== STRATEGY PARAMETERS ===
input group "=== Strategy Settings ==="
input int      MagicNumber = 123456;           // Magic Number for trade identification
input double   LotSize = 0.01;                 // Fixed lot size (if FixedLot mode)
input bool     UseAutoLot = true;              // Use automatic lot sizing

input group "=== Risk Management ==="
input double   RiskPercent = 2.0;              // Risk percentage per trade
input double   MaxDrawdownPercent = 20.0;      // Maximum drawdown threshold
input int      MaxTradesPerDay = 5;            // Maximum trades per day
input double   StopLossPoints = 500;           // Stop loss in points
input double   TakeProfitPoints = 1000;        // Take profit in points

input group "=== Visual & Alerts ==="
input bool     ShowPanel = true;               // Show information panel
input bool     EnableAlerts = true;            // Enable trading alerts
input bool     SendNotifications = false;      // Send push notifications

//--- Global Variables
int totalTradesToday = 0;
datetime lastTradeDate = 0;
double currentDrawdown = 0.0;

//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit()
{
   Print("Mt5-Lab Professional EA initialized - Magic: ", MagicNumber);
   
   // Validate inputs
   if(LotSize <= 0 || RiskPercent <= 0)
   {
      Alert("Invalid input parameters!");
      return INIT_FAILED;
   }
   
   // Initialize daily trade counter
   ResetDailyCounter();
   
   return INIT_SUCCEEDED;
}

//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   Print("Mt5-Lab Professional EA deinitialized. Reason: ", reason);
   
   // Clean up objects
   if(ShowPanel)
      DeleteInfoPanel();
}

//+------------------------------------------------------------------+
//| Expert tick function                                             |
//+------------------------------------------------------------------+
void OnTick()
{
   // Check daily reset
   CheckDailyReset();
   
   // Update drawdown
   UpdateDrawdown();
   
   // Check risk management
   if(!PassRiskManagement())
      return;
   
   // Your trading logic here
   CheckTradingSignals();
   
   // Update information panel
   if(ShowPanel)
      UpdateInfoPanel();
}

//+------------------------------------------------------------------+
//| Check trading signals                                            |
//+------------------------------------------------------------------+
void CheckTradingSignals()
{
   // Implement your trading strategy here
   // This is a template - replace with actual logic
   
   // Example: Simple moving average crossover
   double ma_fast = iMA(_Symbol, PERIOD_CURRENT, 10, 0, MODE_SMA, PRICE_CLOSE, 1);
   double ma_slow = iMA(_Symbol, PERIOD_CURRENT, 20, 0, MODE_SMA, PRICE_CLOSE, 1);
   
   if(ma_fast > ma_slow && !HasOpenPosition(ORDER_TYPE_BUY))
   {
      OpenTrade(ORDER_TYPE_BUY);
   }
   else if(ma_fast < ma_slow && !HasOpenPosition(ORDER_TYPE_SELL))
   {
      OpenTrade(ORDER_TYPE_SELL);
   }
}

//+------------------------------------------------------------------+
//| Open trade function                                              |
//+------------------------------------------------------------------+
bool OpenTrade(ENUM_ORDER_TYPE orderType)
{
   if(totalTradesToday >= MaxTradesPerDay)
      return false;
   
   double lotSize = UseAutoLot ? CalculateAutoLot() : LotSize;
   double price = (orderType == ORDER_TYPE_BUY) ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double sl = CalculateStopLoss(orderType, price);
   double tp = CalculateTakeProfit(orderType, price);
   
   MqlTradeRequest request = {};
   MqlTradeResult result = {};
   
   request.action = TRADE_ACTION_DEAL;
   request.symbol = _Symbol;
   request.volume = lotSize;
   request.type = orderType;
   request.price = price;
   request.sl = sl;
   request.tp = tp;
   request.magic = MagicNumber;
   request.comment = "Mt5-Lab Professional EA";
   
   if(OrderSend(request, result))
   {
      totalTradesToday++;
      lastTradeDate = TimeCurrent();
      
      if(EnableAlerts)
         Alert("Trade opened: ", EnumToString(orderType), " at ", price);
      
      return true;
   }
   
   return false;
}

//+------------------------------------------------------------------+
//| Calculate automatic lot size                                     |
//+------------------------------------------------------------------+
double CalculateAutoLot()
{
   double balance = AccountInfoDouble(ACCOUNT_BALANCE);
   double riskAmount = balance * RiskPercent / 100.0;
   double tickValue = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE);
   double lotSize = riskAmount / (StopLossPoints * tickValue);
   
   double minLot = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double maxLot = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   
   lotSize = MathMax(minLot, MathMin(maxLot, lotSize));
   
   return NormalizeDouble(lotSize, 2);
}

//+------------------------------------------------------------------+
//| Calculate stop loss                                              |
//+------------------------------------------------------------------+
double CalculateStopLoss(ENUM_ORDER_TYPE orderType, double price)
{
   double point = SymbolInfoDouble(_Symbol, SYMBOL_POINT);
   
   if(orderType == ORDER_TYPE_BUY)
      return price - StopLossPoints * point;
   else
      return price + StopLossPoints * point;
}

//+------------------------------------------------------------------+
//| Calculate take profit                                            |
//+------------------------------------------------------------------+
double CalculateTakeProfit(ENUM_ORDER_TYPE orderType, double price)
{
   double point = SymbolInfoDouble(_Symbol, SYMBOL_POINT);
   
   if(orderType == ORDER_TYPE_BUY)
      return price + TakeProfitPoints * point;
   else
      return price - TakeProfitPoints * point;
}

//+------------------------------------------------------------------+
//| Check if position exists                                         |
//+------------------------------------------------------------------+
bool HasOpenPosition(ENUM_ORDER_TYPE orderType)
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      if(PositionSelectByTicket(PositionGetTicket(i)))
      {
         if(PositionGetString(POSITION_SYMBOL) == _Symbol && 
            PositionGetInteger(POSITION_MAGIC) == MagicNumber &&
            PositionGetInteger(POSITION_TYPE) == orderType)
            return true;
      }
   }
   return false;
}

//+------------------------------------------------------------------+
//| Risk management check                                            |
//+------------------------------------------------------------------+
bool PassRiskManagement()
{
   if(currentDrawdown > MaxDrawdownPercent)
   {
      if(EnableAlerts)
         Alert("Trading stopped - Maximum drawdown reached: ", currentDrawdown, "%");
      return false;
   }
   
   return true;
}

//+------------------------------------------------------------------+
//| Update drawdown calculation                                      |
//+------------------------------------------------------------------+
void UpdateDrawdown()
{
   double balance = AccountInfoDouble(ACCOUNT_BALANCE);
   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   
   if(balance > 0)
      currentDrawdown = (balance - equity) / balance * 100.0;
}

//+------------------------------------------------------------------+
//| Reset daily counter                                              |
//+------------------------------------------------------------------+
void ResetDailyCounter()
{
   datetime current = TimeCurrent();
   MqlDateTime dt;
   TimeToStruct(current, dt);
   
   datetime dayStart = StructToTime(dt) - (dt.hour * 3600 + dt.min * 60 + dt.sec);
   
   if(lastTradeDate < dayStart)
      totalTradesToday = 0;
}

//+------------------------------------------------------------------+
//| Check for daily reset                                            |
//+------------------------------------------------------------------+
void CheckDailyReset()
{
   static datetime lastCheck = 0;
   datetime current = TimeCurrent();
   
   if(current - lastCheck > 3600) // Check every hour
   {
      ResetDailyCounter();
      lastCheck = current;
   }
}

//+------------------------------------------------------------------+
//| Update information panel                                          |
//+------------------------------------------------------------------+
void UpdateInfoPanel()
{
   // Implementation for information panel
   // This would create/update visual objects showing EA status
}

//+------------------------------------------------------------------+
//| Delete information panel                                          |
//+------------------------------------------------------------------+
void DeleteInfoPanel()
{
   // Implementation to clean up panel objects
   ObjectsDeleteAll(0, "Mt5Lab_");
}

//+------------------------------------------------------------------+
//| OnTester function for optimization                               |
//+------------------------------------------------------------------+
double OnTester()
{
   double profit = TesterStatistics(STAT_PROFIT);
   double drawdown = TesterStatistics(STAT_BALANCE_DD);
   double profitFactor = TesterStatistics(STAT_PROFIT_FACTOR);
   
   if(drawdown == 0) drawdown = 1;
   
   return profitFactor * (profit / drawdown);
}
