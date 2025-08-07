import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.enhanced_agents import EnhancedAgentCoordinator

class AnalyticsDashboard:
    def __init__(self):
        self.app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
        self.coordinator = EnhancedAgentCoordinator()
        self.setup_layout()
        self.setup_callbacks()
    
    def generate_sample_data(self):
        """Generate sample business data for demonstration"""
        # Sales data
        dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
        sales_data = pd.DataFrame({
            'date': dates,
            'revenue': np.random.normal(10000, 2000, len(dates)).cumsum(),
            'leads': np.random.poisson(15, len(dates)),
            'conversions': np.random.poisson(3, len(dates)),
            'agent': np.random.choice(['Sales', 'Strategy', 'CRM'], len(dates))
        })
        
        # Customer data
        customer_data = pd.DataFrame({
            'customer_id': range(1, 501),
            'acquisition_date': pd.date_range(start='2024-01-01', periods=500, freq='H'),
            'lifetime_value': np.random.exponential(5000, 500),
            'satisfaction_score': np.random.normal(8, 1.5, 500),
            'churn_risk': np.random.beta(2, 5, 500),
            'segment': np.random.choice(['Enterprise', 'SMB', 'Startup'], 500)
        })
        
        # Market data
        market_data = pd.DataFrame({
            'date': pd.date_range(start='2024-01-01', periods=52, freq='W'),
            'market_share': np.random.normal(0.15, 0.02, 52),
            'competitor_1': np.random.normal(0.25, 0.03, 52),
            'competitor_2': np.random.normal(0.20, 0.025, 52),
            'market_size': np.random.normal(1000000, 50000, 52)
        })
        
        return sales_data, customer_data, market_data
    
    def setup_layout(self):
        """Setup dashboard layout"""
        self.app.layout = dbc.Container([
            # Header
            dbc.Row([
                dbc.Col([
                    html.H1("🤖 Virtual AI World - Analytics Dashboard",
                           className="text-center mb-4",
                           style={'color': '#2c3e50'}),
                    html.Hr()
                ])
            ]),
            
            # KPI Cards
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("$2.5M", className="text-primary"),
                            html.P("Total Revenue", className="text-muted")
                        ])
                    ], className="mb-3")
                ], md=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("1,247", className="text-success"),
                            html.P("Active Customers", className="text-muted")
                        ])
                    ], className="mb-3")
                ], md=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("23%", className="text-info"),
                            html.P("Conversion Rate", className="text-muted")
                        ])
                    ], className="mb-3")
                ], md=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("8.2/10", className="text-warning"),
                            html.P("Customer Satisfaction", className="text-muted")
                        ])
                    ], className="mb-3")
                ], md=3)
            ]),
            
            # Main Charts
            dbc.Row([
                # Revenue Chart
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("📈 Revenue Trends"),
                        dbc.CardBody([
                            dcc.Graph(id="revenue-chart")
                        ])
                    ])
                ], md=8),
                
                # Agent Activity
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("🤖 Agent Activity"),
                        dbc.CardBody([
                            dcc.Graph(id="agent-activity-chart")
                        ])
                    ])
                ], md=4)
            ], className="mb-4"),
            
            dbc.Row([
                # Customer Analysis
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("👥 Customer Segmentation"),
                        dbc.CardBody([
                            dcc.Graph(id="customer-segment-chart")
                        ])
                    ])
                ], md=6),
                
                # Market Position
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("🎯 Market Position"),
                        dbc.CardBody([
                            dcc.Graph(id="market-position-chart")
                        ])
                    ])
                ], md=6)
            ], className="mb-4"),
            
            # Advanced Analytics
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("🔍 Advanced Analytics"),
                        dbc.CardBody([
                            dbc.Tabs([
                                dbc.Tab(label="Sales Funnel", tab_id="sales-funnel"),
                                dbc.Tab(label="Customer Lifetime Value", tab_id="clv"),
                                dbc.Tab(label="Churn Prediction", tab_id="churn"),
                                dbc.Tab(label="AI Insights", tab_id="ai-insights")
                            ], id="advanced-tabs", active_tab="sales-funnel"),
                            html.Div(id="advanced-content")
                        ])
                    ])
                ])
            ], className="mb-4"),
            
            # AI Chat Integration
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("💬 Ask Your AI Analysts"),
                        dbc.CardBody([
                            dbc.InputGroup([
                                dbc.Input(
                                    id="dashboard-query",
                                    placeholder="Ask about your business metrics...",
                                    type="text"
                                ),
                                dbc.Button("Ask AI", id="ask-ai-btn", color="primary")
                            ]),
                            html.Div(id="ai-response", className="mt-3")
                        ])
                    ])
                ])
            ])
            
        ], fluid=True)
    
    def setup_callbacks(self):
        """Setup dashboard callbacks"""
        
        @self.app.callback(
            Output("revenue-chart", "figure"),
            Input("revenue-chart", "id")
        )
        def update_revenue_chart(_):
            sales_data, _, _ = self.generate_sample_data()
            
            fig = px.line(
                sales_data, 
                x='date', 
                y='revenue',
                title="Revenue Over Time",
                labels={'revenue': 'Revenue ($)', 'date': 'Date'}
            )
            
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
            )
            
            return fig
        
        @self.app.callback(
            Output("agent-activity-chart", "figure"),
            Input("agent-activity-chart", "id")
        )
        def update_agent_activity(_):
            # Simulate agent activity data
            agent_data = {
                'Agent': ['Sales Agent', 'Strategy Agent', 'CRM Agent'],
                'Interactions': [245, 156, 189],
                'Success Rate': [0.78, 0.82, 0.85]
            }
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                name='Interactions',
                x=agent_data['Agent'],
                y=agent_data['Interactions'],
                yaxis='y',
                offsetgroup=1
            ))
            
            fig.add_trace(go.Scatter(
                name='Success Rate',
                x=agent_data['Agent'],
                y=[rate * 100 for rate in agent_data['Success Rate']],
                yaxis='y2',
                mode='lines+markers',
                line=dict(color='red', width=3)
            ))
            
            fig.update_layout(
                xaxis=dict(domain=[0, 1]),
                yaxis=dict(title="Interactions", side="left"),
                yaxis2=dict(title="Success Rate (%)", side="right", overlaying="y"),
                legend=dict(x=0.1, y=1.1),
                plot_bgcolor='rgba(0,0,0,0)'
            )
            
            return fig
        
        @self.app.callback(
            Output("customer-segment-chart", "figure"),
            Input("customer-segment-chart", "id")
        )
        def update_customer_segments(_):
            _, customer_data, _ = self.generate_sample_data()
            
            segment_counts = customer_data['segment'].value_counts()
            
            fig = px.pie(
                values=segment_counts.values,
                names=segment_counts.index,
                title="Customer Distribution by Segment"
            )
            
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)')
            
            return fig
        
        @self.app.callback(
            Output("market-position-chart", "figure"),
            Input("market-position-chart", "id")
        )
        def update_market_position(_):
            _, _, market_data = self.generate_sample_data()
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=market_data['date'],
                y=market_data['market_share'],
                mode='lines',
                name='Our Market Share',
                line=dict(color='blue', width=3)
            ))
            
            fig.add_trace(go.Scatter(
                x=market_data['date'],
                y=market_data['competitor_1'],
                mode='lines',
                name='Competitor 1',
                line=dict(color='red', width=2, dash='dash')
            ))
            
            fig.add_trace(go.Scatter(
                x=market_data['date'],
                y=market_data['competitor_2'],
                mode='lines',
                name='Competitor 2',
                line=dict(color='green', width=2, dash='dot')
            ))
            
            fig.update_layout(
                title="Market Share Comparison",
                xaxis_title="Date",
                yaxis_title="Market Share",
                plot_bgcolor='rgba(0,0,0,0)'
            )
            
            return fig
        
        @self.app.callback(
            Output("advanced-content", "children"),
            Input("advanced-tabs", "active_tab")
        )
        def update_advanced_content(active_tab):
            if active_tab == "sales-funnel":
                # Sales funnel visualization
                funnel_data = {
                    'Stage': ['Leads', 'Qualified', 'Proposal', 'Negotiation', 'Closed'],
                    'Count': [1000, 400, 200, 100, 75],
                    'Conversion': [100, 40, 20, 10, 7.5]
                }
                
                fig = go.Figure(go.Funnel(
                    y=funnel_data['Stage'],
                    x=funnel_data['Count'],
                    textinfo="value+percent initial"
                ))
                
                fig.update_layout(title="Sales Funnel Analysis")
                
                return dcc.Graph(figure=fig)
            
            elif active_tab == "clv":
                # Customer Lifetime Value analysis
                _, customer_data, _ = self.generate_sample_data()
                
                fig = px.histogram(
                    customer_data,
                    x='lifetime_value',
                    color='segment',
                    title="Customer Lifetime Value Distribution",
                    labels={'lifetime_value': 'Customer Lifetime Value ($)'}
                )
                
                return dcc.Graph(figure=fig)
            
            elif active_tab == "churn":
                # Churn prediction visualization
                _, customer_data, _ = self.generate_sample_data()
                
                fig = px.scatter(
                    customer_data,
                    x='satisfaction_score',
                    y='churn_risk',
                    color='segment',
                    size='lifetime_value',
                    title="Churn Risk vs Customer Satisfaction",
                    labels={
                        'satisfaction_score': 'Satisfaction Score',
                        'churn_risk': 'Churn Risk'
                    }
                )
                
                return dcc.Graph(figure=fig)
            
            elif active_tab == "ai-insights":
                # AI-generated insights
                insights = [
                    "🎯 Sales conversion rate improved by 15% this quarter",
                    "📈 Enterprise segment shows highest growth potential",
                    "⚠️ 23 customers identified as high churn risk",
                    "💡 Recommendation: Focus on customer satisfaction improvement",
                    "🔍 Market share growing faster than main competitors"
                ]
                
                return html.Div([
                    html.H5("🤖 AI-Generated Business Insights"),
                    html.Ul([html.Li(insight) for insight in insights])
                ])
        
        @self.app.callback(
            Output("ai-response", "children"),
            Input("ask-ai-btn", "n_clicks"),
            Input("dashboard-query", "value")
        )
        def handle_ai_query(n_clicks, query):
            if n_clicks and query:
                # Process query with AI coordinator
                result = self.coordinator.route_message(f"Dashboard query: {query}")
                
                return dbc.Alert([
                    html.H6(f"🤖 {result['agent']}:", className="mb-2"),
                    html.P(result['response'])
                ], color="info")
            
            return ""
    
    def run(self, debug=True, port=8050):
        """Run the dashboard"""
        print(f"🚀 Starting Analytics Dashboard on http://localhost:{port}")
        self.app.run_server(debug=debug, port=port, host='0.0.0.0')

if __name__ == "__main__":
    dashboard = AnalyticsDashboard()
    dashboard.run()
