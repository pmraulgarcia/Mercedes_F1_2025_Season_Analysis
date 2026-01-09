"""
Mercedes F1 2025 Season - Data Visualization Dashboard
======================================================
This script creates comprehensive visualizations for Mercedes' performance
during the 2025 Formula 1 season.

Author: Data Analysis Team
Date: January 2026
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from matplotlib.patches import Rectangle
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 10)
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 11

# Mercedes brand colors
MERCEDES_TEAL = '#00D2BE'
MERCEDES_SILVER = '#A0A0A0'
RUSSELL_COLOR = '#00D2BE'
ANTONELLI_COLOR = '#6CD4FF'

# Load and prepare data
def load_data():
    """Load Mercedes 2025 season data from Excel database"""
    try:
        df = pd.read_excel('F1_2025_db_new_Ok.xlsx', sheet_name='F1_2025_db')
    except FileNotFoundError:
        print("Note: Using sample data for demonstration")
        # Sample data structure for demonstration
        return create_sample_data()
    
    mercedes = df[df['Team'] == 'Mercedes'].copy()
    
    # Convert numeric columns
    numeric_cols = ['Qualifying_Pos', 'Race_Result_Pos', 'Race_Result_Pts', 'Sprint_Pos', 'Sprint_Pts']
    for col in numeric_cols:
        mercedes[col] = pd.to_numeric(mercedes[col], errors='coerce')
    
    # Create round order
    round_order = [f'R{i}' for i in range(1, 25)]
    mercedes['Round_Num'] = pd.Categorical(mercedes['Round'], categories=round_order, ordered=True)
    mercedes = mercedes.sort_values('Round_Num')
    
    return mercedes

def create_sample_data():
    """Create sample data for demonstration purposes"""
    rounds = [f'R{i}' for i in range(1, 25)]
    drivers = ['George Russell', 'Kimi Antonelli']
    data = []
    
    np.random.seed(42)
    for i, round_num in enumerate(rounds):
        for driver in drivers:
            if driver == 'George Russell':
                quali_pos = np.random.randint(1, 8)
                race_pos = np.random.randint(1, 7)
                points = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1][race_pos-1] if race_pos <= 10 else 0
            else:
                quali_pos = np.random.randint(4, 12)
                race_pos = np.random.randint(4, 12)
                points = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1][race_pos-1] if race_pos <= 10 else 0
            
            data.append({
                'Round': round_num,
                'DRIVER': driver,
                'Qualifying_Pos': quali_pos,
                'Race_Result_Pos': race_pos,
                'Race_Result_Pts': points,
                'Sprint_Pts': 0
            })
    
    return pd.DataFrame(data)

def plot_season_progression(mercedes):
    """Plot cumulative points progression throughout the season"""
    russell_data = mercedes[mercedes['DRIVER'].str.contains('Russell', case=False, na=False)]
    antonelli_data = mercedes[mercedes['DRIVER'].str.contains('Antonelli', case=False, na=False)]
    
    rounds = sorted(mercedes['Round'].unique())
    russell_cumulative = []
    antonelli_cumulative = []
    team_cumulative = []
    
    russell_total = 0
    antonelli_total = 0
    
    for round_num in rounds:
        russell_round = russell_data[russell_data['Round'] == round_num]
        antonelli_round = antonelli_data[antonelli_data['Round'] == round_num]
        
        if not russell_round.empty:
            russell_pts = (russell_round['Race_Result_Pts'].iloc[0] if pd.notna(russell_round['Race_Result_Pts'].iloc[0]) else 0) + \
                         (russell_round['Sprint_Pts'].iloc[0] if pd.notna(russell_round['Sprint_Pts'].iloc[0]) else 0)
            russell_total += russell_pts
        
        if not antonelli_round.empty:
            antonelli_pts = (antonelli_round['Race_Result_Pts'].iloc[0] if pd.notna(antonelli_round['Race_Result_Pts'].iloc[0]) else 0) + \
                           (antonelli_round['Sprint_Pts'].iloc[0] if pd.notna(antonelli_round['Sprint_Pts'].iloc[0]) else 0)
            antonelli_total += antonelli_pts
        
        russell_cumulative.append(russell_total)
        antonelli_cumulative.append(antonelli_total)
        team_cumulative.append(russell_total + antonelli_total)
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10))
    
    # Individual driver progression
    round_nums = range(1, len(rounds) + 1)
    ax1.plot(round_nums, russell_cumulative, marker='o', linewidth=2.5, 
             color=RUSSELL_COLOR, label='George Russell', markersize=6)
    ax1.plot(round_nums, antonelli_cumulative, marker='s', linewidth=2.5, 
             color=ANTONELLI_COLOR, label='Kimi Antonelli', markersize=6)
    
    ax1.fill_between(round_nums, russell_cumulative, alpha=0.2, color=RUSSELL_COLOR)
    ax1.fill_between(round_nums, antonelli_cumulative, alpha=0.2, color=ANTONELLI_COLOR)
    
    ax1.set_xlabel('Race Number', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Cumulative Points', fontsize=12, fontweight='bold')
    ax1.set_title('Mercedes Drivers - Season Points Progression', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=11)
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(round_nums)
    
    # Team total progression
    ax2.plot(round_nums, team_cumulative, marker='D', linewidth=3, 
             color=MERCEDES_TEAL, label='Mercedes Total', markersize=7)
    ax2.fill_between(round_nums, team_cumulative, alpha=0.3, color=MERCEDES_TEAL)
    
    # Add milestone markers
    milestones = [100, 200, 300, 400]
    for milestone in milestones:
        if milestone < max(team_cumulative):
            ax2.axhline(y=milestone, color='gray', linestyle='--', alpha=0.5, linewidth=1)
            ax2.text(0.5, milestone, f'{milestone} pts', fontsize=9, va='bottom')
    
    ax2.set_xlabel('Race Number', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Cumulative Team Points', fontsize=12, fontweight='bold')
    ax2.set_title('Mercedes Team - Total Points Progression', fontsize=14, fontweight='bold')
    ax2.legend(loc='upper left', fontsize=11)
    ax2.grid(True, alpha=0.3)
    ax2.set_xticks(round_nums)
    
    plt.tight_layout()
    plt.savefig('mercedes_season_progression.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: mercedes_season_progression.png")
    plt.close()

def plot_race_results_heatmap(mercedes):
    """Create a heatmap showing race finishing positions"""
    russell_data = mercedes[mercedes['DRIVER'].str.contains('Russell', case=False, na=False)]
    antonelli_data = mercedes[mercedes['DRIVER'].str.contains('Antonelli', case=False, na=False)]
    
    rounds = sorted(mercedes['Round'].unique())
    results_data = []
    
    for round_num in rounds:
        russell_pos = russell_data[russell_data['Round'] == round_num]['Race_Result_Pos'].iloc[0]
        antonelli_pos = antonelli_data[antonelli_data['Round'] == round_num]['Race_Result_Pos'].iloc[0]
        
        results_data.append({
            'Round': int(round_num.replace('R', '')),
            'Russell': russell_pos if pd.notna(russell_pos) and russell_pos > 0 else 20,
            'Antonelli': antonelli_pos if pd.notna(antonelli_pos) and antonelli_pos > 0 else 20
        })
    
    results_df = pd.DataFrame(results_data)
    
    fig, ax = plt.subplots(figsize=(16, 6))
    
    # Create heatmap data
    heatmap_data = results_df[['Russell', 'Antonelli']].T
    
    # Custom colormap (inverted - lower position number = better = darker color)
    cmap = sns.color_palette("RdYlGn_r", as_cmap=True)
    
    sns.heatmap(heatmap_data, annot=True, fmt='.0f', cmap=cmap, 
                cbar_kws={'label': 'Finishing Position'}, 
                linewidths=0.5, linecolor='white',
                vmin=1, vmax=20, ax=ax)
    
    ax.set_title('Mercedes 2025 - Race Finishing Positions Heatmap', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Grand Prix Round', fontsize=12, fontweight='bold')
    ax.set_ylabel('Driver', fontsize=12, fontweight='bold')
    ax.set_xticklabels(range(1, 25), rotation=0)
    
    plt.tight_layout()
    plt.savefig('mercedes_race_results_heatmap.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: mercedes_race_results_heatmap.png")
    plt.close()

def plot_points_distribution(mercedes):
    """Visualize points scoring distribution"""
    russell_data = mercedes[mercedes['DRIVER'].str.contains('Russell', case=False, na=False)]
    antonelli_data = mercedes[mercedes['DRIVER'].str.contains('Antonelli', case=False, na=False)]
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 10))
    
    # Points per race - Bar chart
    rounds = sorted(mercedes['Round'].unique())
    round_nums = range(1, len(rounds) + 1)
    
    russell_points = []
    antonelli_points = []
    
    for round_num in rounds:
        r_round = russell_data[russell_data['Round'] == round_num]
        a_round = antonelli_data[antonelli_data['Round'] == round_num]
        
        r_pts = (r_round['Race_Result_Pts'].iloc[0] if not r_round.empty and pd.notna(r_round['Race_Result_Pts'].iloc[0]) else 0) + \
                (r_round['Sprint_Pts'].iloc[0] if not r_round.empty and pd.notna(r_round['Sprint_Pts'].iloc[0]) else 0)
        a_pts = (a_round['Race_Result_Pts'].iloc[0] if not a_round.empty and pd.notna(a_round['Race_Result_Pts'].iloc[0]) else 0) + \
                (a_round['Sprint_Pts'].iloc[0] if not a_round.empty and pd.notna(a_round['Sprint_Pts'].iloc[0]) else 0)
        
        russell_points.append(r_pts)
        antonelli_points.append(a_pts)
    
    x = np.arange(len(round_nums))
    width = 0.35
    
    ax1.bar(x - width/2, russell_points, width, label='Russell', color=RUSSELL_COLOR, alpha=0.8)
    ax1.bar(x + width/2, antonelli_points, width, label='Antonelli', color=ANTONELLI_COLOR, alpha=0.8)
    
    ax1.set_xlabel('Race Number', fontweight='bold')
    ax1.set_ylabel('Points Scored', fontweight='bold')
    ax1.set_title('Points Scored Per Race', fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(round_nums, rotation=45)
    ax1.legend()
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Pie chart - Total points contribution
    total_russell = sum(russell_points)
    total_antonelli = sum(antonelli_points)
    
    colors = [RUSSELL_COLOR, ANTONELLI_COLOR]
    explode = (0.05, 0.05)
    
    ax2.pie([total_russell, total_antonelli], labels=['Russell', 'Antonelli'], 
            autopct='%1.1f%%', startangle=90, colors=colors, explode=explode,
            textprops={'fontsize': 12, 'fontweight': 'bold'})
    ax2.set_title('Team Points Contribution', fontweight='bold')
    
    # Finishing position distribution
    russell_positions = russell_data[russell_data['Race_Result_Pos'] > 0]['Race_Result_Pos'].values
    antonelli_positions = antonelli_data[antonelli_data['Race_Result_Pos'] > 0]['Race_Result_Pos'].values
    
    position_bins = [0, 3, 6, 10, 20]
    position_labels = ['Podium (1-3)', 'Points (4-6)', 'Points (7-10)', 'No Points (11+)']
    
    russell_dist = pd.cut(russell_positions, bins=position_bins, labels=position_labels).value_counts()
    antonelli_dist = pd.cut(antonelli_positions, bins=position_bins, labels=position_labels).value_counts()
    
    x_pos = np.arange(len(position_labels))
    width = 0.35
    
    ax3.barh(x_pos - width/2, russell_dist.values, width, label='Russell', color=RUSSELL_COLOR, alpha=0.8)
    ax3.barh(x_pos + width/2, antonelli_dist.values, width, label='Antonelli', color=ANTONELLI_COLOR, alpha=0.8)
    
    ax3.set_yticks(x_pos)
    ax3.set_yticklabels(position_labels)
    ax3.set_xlabel('Number of Races', fontweight='bold')
    ax3.set_title('Finishing Position Distribution', fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3, axis='x')
    
    # Qualifying vs Race Performance
    russell_quali = russell_data[russell_data['Qualifying_Pos'] > 0]['Qualifying_Pos'].mean()
    russell_race = russell_data[russell_data['Race_Result_Pos'] > 0]['Race_Result_Pos'].mean()
    antonelli_quali = antonelli_data[antonelli_data['Qualifying_Pos'] > 0]['Qualifying_Pos'].mean()
    antonelli_race = antonelli_data[antonelli_data['Race_Result_Pos'] > 0]['Race_Result_Pos'].mean()
    
    categories = ['Qualifying\nAverage', 'Race\nAverage']
    russell_avgs = [russell_quali, russell_race]
    antonelli_avgs = [antonelli_quali, antonelli_race]
    
    x_cat = np.arange(len(categories))
    width = 0.35
    
    ax4.bar(x_cat - width/2, russell_avgs, width, label='Russell', color=RUSSELL_COLOR, alpha=0.8)
    ax4.bar(x_cat + width/2, antonelli_avgs, width, label='Antonelli', color=ANTONELLI_COLOR, alpha=0.8)
    
    # Add value labels on bars
    for i, (r_val, a_val) in enumerate(zip(russell_avgs, antonelli_avgs)):
        ax4.text(i - width/2, r_val + 0.2, f'P{r_val:.1f}', ha='center', fontweight='bold')
        ax4.text(i + width/2, a_val + 0.2, f'P{a_val:.1f}', ha='center', fontweight='bold')
    
    ax4.set_ylabel('Average Position', fontweight='bold')
    ax4.set_title('Qualifying vs Race Performance', fontweight='bold')
    ax4.set_xticks(x_cat)
    ax4.set_xticklabels(categories)
    ax4.legend()
    ax4.grid(True, alpha=0.3, axis='y')
    ax4.invert_yaxis()  # Better positions are at the top
    
    plt.tight_layout()
    plt.savefig('mercedes_points_distribution.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: mercedes_points_distribution.png")
    plt.close()

def plot_qualifying_race_comparison(mercedes):
    """Compare qualifying and race positions for both drivers"""
    russell_data = mercedes[mercedes['DRIVER'].str.contains('Russell', case=False, na=False)]
    antonelli_data = mercedes[mercedes['DRIVER'].str.contains('Antonelli', case=False, na=False)]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Russell
    russell_quali = russell_data[russell_data['Qualifying_Pos'] > 0]['Qualifying_Pos'].values
    russell_race = russell_data[russell_data['Race_Result_Pos'] > 0]['Race_Result_Pos'].values
    
    ax1.scatter(russell_quali, russell_race, s=100, alpha=0.6, color=RUSSELL_COLOR)
    ax1.plot([1, 20], [1, 20], 'k--', alpha=0.3, label='No change')
    
    # Calculate positions gained/lost
    for quali, race in zip(russell_quali, russell_race):
        if quali < race:  # Lost positions
            ax1.arrow(quali, quali, 0, race-quali-0.3, head_width=0.3, head_length=0.3, 
                     fc='red', ec='red', alpha=0.5, linewidth=1)
        elif quali > race:  # Gained positions
            ax1.arrow(quali, quali, 0, race-quali+0.3, head_width=0.3, head_length=0.3, 
                     fc='green', ec='green', alpha=0.5, linewidth=1)
    
    ax1.set_xlabel('Qualifying Position', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Race Finishing Position', fontsize=12, fontweight='bold')
    ax1.set_title('George Russell - Qualifying vs Race Position', fontsize=13, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.invert_xaxis()
    ax1.invert_yaxis()
    ax1.legend()
    
    # Antonelli
    antonelli_quali = antonelli_data[antonelli_data['Qualifying_Pos'] > 0]['Qualifying_Pos'].values
    antonelli_race = antonelli_data[antonelli_data['Race_Result_Pos'] > 0]['Race_Result_Pos'].values
    
    ax2.scatter(antonelli_quali, antonelli_race, s=100, alpha=0.6, color=ANTONELLI_COLOR)
    ax2.plot([1, 20], [1, 20], 'k--', alpha=0.3, label='No change')
    
    for quali, race in zip(antonelli_quali, antonelli_race):
        if quali < race:
            ax2.arrow(quali, quali, 0, race-quali-0.3, head_width=0.3, head_length=0.3, 
                     fc='red', ec='red', alpha=0.5, linewidth=1)
        elif quali > race:
            ax2.arrow(quali, quali, 0, race-quali+0.3, head_width=0.3, head_length=0.3, 
                     fc='green', ec='green', alpha=0.5, linewidth=1)
    
    ax2.set_xlabel('Qualifying Position', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Race Finishing Position', fontsize=12, fontweight='bold')
    ax2.set_title('Kimi Antonelli - Qualifying vs Race Position', fontsize=13, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.invert_xaxis()
    ax2.invert_yaxis()
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('mercedes_quali_race_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: mercedes_quali_race_comparison.png")
    plt.close()

def main():
    """Main execution function"""
    print("\n" + "="*60)
    print("MERCEDES F1 2025 SEASON - VISUALIZATION DASHBOARD")
    print("="*60 + "\n")
    
    print("Loading data...")
    mercedes = load_data()
    
    print("Generating visualizations...\n")
    
    # Generate all visualizations
    plot_season_progression(mercedes)
    plot_race_results_heatmap(mercedes)
    plot_points_distribution(mercedes)
    plot_qualifying_race_comparison(mercedes)
    
    print("\n" + "="*60)
    print("✅ ALL VISUALIZATIONS COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\nGenerated files:")
    print("  1. mercedes_season_progression.png")
    print("  2. mercedes_race_results_heatmap.png")
    print("  3. mercedes_points_distribution.png")
    print("  4. mercedes_quali_race_comparison.png")
    print("\nThese visualizations can be embedded in your article.")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
