//+------------------------------------------------------------------+
//|                                    Professional_Indicator.mq5   |
//|                         Mt5-Lab Professional Trading Suite      |
//|                    https://github.com/USER/Mt5-Lab              |
//+------------------------------------------------------------------+
#property copyright "Mt5-Lab Professional Trading Suite"
#property link      "https://github.com/USER/Mt5-Lab"
#property version   "1.00"
#property strict

#property indicator_chart_window
#property indicator_buffers 4
#property indicator_plots   4

//--- Plot settings
#property indicator_label1  "Buy Signal"
#property indicator_type1   DRAW_ARROW
#property indicator_color1  clrBlue
#property indicator_style1  STYLE_SOLID
#property indicator_width1  2

#property indicator_label2  "Sell Signal"
#property indicator_type2   DRAW_ARROW
#property indicator_color2  clrRed
#property indicator_style2  STYLE_SOLID
#property indicator_width2  2

//--- Input Parameters
input group "=== Strategy Settings ==="
input int      FastMA_Period = 10;             // Fast MA Period
input int      SlowMA_Period = 20;             // Slow MA Period
input ENUM_MA_METHOD MA_Method = MODE_SMA;     // MA Method

input group "=== Signal Settings ==="
input bool     EnableArrows = true;            // Show signal arrows
input bool     EnableAlerts = true;            // Enable alerts
input bool     NonRepaint = true;              // Non-repaint mode (use closed bars)

input group "=== Visual Settings ==="
input bool     ShowPanel = true;               // Show information panel
input color    PanelColor = clrDarkBlue;       // Panel background color
input color    TextColor = clrWhite;           // Panel text color

//--- Indicator buffers
double BuySignalBuffer[];
double SellSignalBuffer[];
double FastMABuffer[];
double SlowMABuffer[];

//--- Global variables
int fastMA_handle;
int slowMA_handle;
datetime lastAlertTime = 0;

//+------------------------------------------------------------------+
//| Custom indicator initialization function                         |
//+------------------------------------------------------------------+
int OnInit()
{
   //--- Indicator buffers mapping
   SetIndexBuffer(0, BuySignalBuffer, INDICATOR_DATA);
   SetIndexBuffer(1, SellSignalBuffer, INDICATOR_DATA);
   SetIndexBuffer(2, FastMABuffer, INDICATOR_CALCULATIONS);
   SetIndexBuffer(3, SlowMABuffer, INDICATOR_CALCULATIONS);
   
   //--- Set arrows
   PlotIndexSetInteger(0, PLOT_ARROW, 233);  // Up arrow
   PlotIndexSetInteger(1, PLOT_ARROW, 234);  // Down arrow
   
   //--- Initialize arrays
   ArraySetAsSeries(BuySignalBuffer, true);
   ArraySetAsSeries(SellSignalBuffer, true);
   ArraySetAsSeries(FastMABuffer, true);
   ArraySetAsSeries(SlowMABuffer, true);
   
   //--- Create MA handles
   fastMA_handle = iMA(_Symbol, PERIOD_CURRENT, FastMA_Period, 0, MA_Method, PRICE_CLOSE);
   slowMA_handle = iMA(_Symbol, PERIOD_CURRENT, SlowMA_Period, 0, MA_Method, PRICE_CLOSE);
   
   if(fastMA_handle == INVALID_HANDLE || slowMA_handle == INVALID_HANDLE)
   {
      Print("Error creating MA handles");
      return INIT_FAILED;
   }
   
   //--- Set indicator properties
   IndicatorSetString(INDICATOR_SHORTNAME, "Mt5-Lab Professional Indicator");
   IndicatorSetInteger(INDICATOR_DIGITS, _Digits);
   
   Print("Mt5-Lab Professional Indicator initialized successfully");
   return INIT_SUCCEEDED;
}

//+------------------------------------------------------------------+
//| Custom indicator iteration function                              |
//+------------------------------------------------------------------+
int OnCalculate(const int rates_total,
                const int prev_calculated,
                const datetime &time[],
                const double &open[],
                const double &high[],
                const double &low[],
                const double &close[],
                const long &tick_volume[],
                const long &volume[],
                const int &spread[])
{
   //--- Check for minimum bars
   if(rates_total < SlowMA_Period + 1)
      return 0;
   
   //--- Get MA data
   int fastMA_copied = CopyBuffer(fastMA_handle, 0, 0, rates_total, FastMABuffer);
   int slowMA_copied = CopyBuffer(slowMA_handle, 0, 0, rates_total, SlowMABuffer);
   
   if(fastMA_copied <= 0 || slowMA_copied <= 0)
   {
      Print("Error copying MA data");
      return prev_calculated;
   }
   
   //--- Set arrays as series
   ArraySetAsSeries(time, true);
   ArraySetAsSeries(open, true);
   ArraySetAsSeries(high, true);
   ArraySetAsSeries(low, true);
   ArraySetAsSeries(close, true);
   
   //--- Calculate signals
   int start = (prev_calculated == 0) ? SlowMA_Period : prev_calculated - 1;
   
   for(int i = start; i < rates_total - (NonRepaint ? 1 : 0); i++)
   {
      int index = rates_total - 1 - i;
      
      //--- Initialize buffers
      BuySignalBuffer[index] = EMPTY_VALUE;
      SellSignalBuffer[index] = EMPTY_VALUE;
      
      //--- Skip if not enough data
      if(index < 1) continue;
      
      //--- Detect crossovers
      bool buySignal = (FastMABuffer[index] > SlowMABuffer[index] && 
                       FastMABuffer[index + 1] <= SlowMABuffer[index + 1]);
      
      bool sellSignal = (FastMABuffer[index] < SlowMABuffer[index] && 
                        FastMABuffer[index + 1] >= SlowMABuffer[index + 1]);
      
      //--- Set signal arrows
      if(buySignal && EnableArrows)
      {
         BuySignalBuffer[index] = low[index] - (high[index] - low[index]) * 0.1;
         
         //--- Send alert
         if(EnableAlerts && index == 0 && time[0] != lastAlertTime)
         {
            Alert("Mt5-Lab: BUY signal on ", _Symbol, " ", EnumToString(PERIOD_CURRENT));
            lastAlertTime = time[0];
         }
      }
      
      if(sellSignal && EnableArrows)
      {
         SellSignalBuffer[index] = high[index] + (high[index] - low[index]) * 0.1;
         
         //--- Send alert
         if(EnableAlerts && index == 0 && time[0] != lastAlertTime)
         {
            Alert("Mt5-Lab: SELL signal on ", _Symbol, " ", EnumToString(PERIOD_CURRENT));
            lastAlertTime = time[0];
         }
      }
   }
   
   //--- Update information panel
   if(ShowPanel)
      UpdateInfoPanel();
   
   return rates_total;
}

//+------------------------------------------------------------------+
//| Update information panel                                          |
//+------------------------------------------------------------------+
void UpdateInfoPanel()
{
   string panelName = "Mt5Lab_InfoPanel";
   
   //--- Create panel background
   if(ObjectFind(0, panelName) < 0)
   {
      ObjectCreate(0, panelName, OBJ_RECTANGLE_LABEL, 0, 0, 0);
      ObjectSetInteger(0, panelName, OBJPROP_CORNER, CORNER_LEFT_UPPER);
      ObjectSetInteger(0, panelName, OBJPROP_XDISTANCE, 10);
      ObjectSetInteger(0, panelName, OBJPROP_YDISTANCE, 30);
      ObjectSetInteger(0, panelName, OBJPROP_XSIZE, 250);
      ObjectSetInteger(0, panelName, OBJPROP_YSIZE, 120);
      ObjectSetInteger(0, panelName, OBJPROP_BGCOLOR, PanelColor);
      ObjectSetInteger(0, panelName, OBJPROP_BORDER_COLOR, clrGray);
      ObjectSetInteger(0, panelName, OBJPROP_BORDER_TYPE, BORDER_FLAT);
      ObjectSetInteger(0, panelName, OBJPROP_WIDTH, 1);
   }
   
   //--- Update panel text
   string infoText = "Mt5-Lab Professional\n" +
                    "Symbol: " + _Symbol + "\n" +
                    "Timeframe: " + EnumToString(PERIOD_CURRENT) + "\n" +
                    "Fast MA: " + IntegerToString(FastMA_Period) + "\n" +
                    "Slow MA: " + IntegerToString(SlowMA_Period) + "\n" +
                    "Status: Active";
   
   string textName = panelName + "_Text";
   if(ObjectFind(0, textName) < 0)
   {
      ObjectCreate(0, textName, OBJ_LABEL, 0, 0, 0);
      ObjectSetInteger(0, textName, OBJPROP_CORNER, CORNER_LEFT_UPPER);
      ObjectSetInteger(0, textName, OBJPROP_XDISTANCE, 15);
      ObjectSetInteger(0, textName, OBJPROP_YDISTANCE, 35);
      ObjectSetInteger(0, textName, OBJPROP_COLOR, TextColor);
   }
   
   ObjectSetString(0, textName, OBJPROP_TEXT, infoText);
}

//+------------------------------------------------------------------+
//| Custom indicator deinitialization function                       |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   //--- Clean up
   if(fastMA_handle != INVALID_HANDLE)
      IndicatorRelease(fastMA_handle);
   if(slowMA_handle != INVALID_HANDLE)
      IndicatorRelease(slowMA_handle);
   
   //--- Delete panel objects
   ObjectsDeleteAll(0, "Mt5Lab_");
   
   Print("Mt5-Lab Professional Indicator deinitialized");
}
