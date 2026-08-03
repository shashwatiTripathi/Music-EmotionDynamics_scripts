#author - Austin, edited by Shashwati
'''Generalizable script written for the inter-affect travel project, contains the code for various plots and correlation analysis'''

#%% Import required modules

import pandas as pd
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import spearmanr
import scipy.stats as stats
from scipy.signal import savgol_filter
from scipy.stats import friedmanchisquare, wilcoxon
from itertools import combinations
from statsmodels.stats.multitest import multipletests
from sklearn.linear_model import LinearRegression
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor

mpl.rcParams["svg.fonttype"] = "none"

#%% # Load data

trait_scores = pd.read_csv("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/behav_scores.csv")  # Behavioral scores
latency_scores = pd.read_csv("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/accLimitedlatencyScores_SixteenthTRtime.csv", header = None).T
accBinary = pd.read_csv("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/accBinarised_SixteenthTRt.csv", header=None).T

expCurve_discreteV = pd.read_csv("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/expCurve_Val.csv", header=None)
expCurve_discreteA = pd.read_csv("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/expCurve_Ar.csv", header=None)
aroAllPart = pd.read_csv("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/arousal_SixteenthTRt.csv", header=None)
valAllPart = pd.read_csv("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/valence_SixteenthTRt.csv", header=None)

acceleration = pd.read_csv("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/acceleration_SixteenthTRt.csv", header=None)

scores = trait_scores.iloc[:,[3,4,5,6,7]]
scores.columns = ['Emotional engagement score', 'Perceptual ability score', 'Musical training score', "Beck's depression inventory", "GAD severity score"]

#z score the scores (across column)
#scores = (scores - scores.mean()) / scores.std()

#%% # Function definitions

def permutedSpearmanP(X,Y):
    def spearmanR(X,Y):
        return spearmanr(X,Y).correlation
    pValpermuted = stats.permutation_test((X,Y), statistic = spearmanR, permutation_type = 'independent', n_resamples = 10000, alternative='two-sided', random_state = 42)
    return pValpermuted
        
def calcSpread(X,Y):
    spread = np.sum(np.sqrt(np.square(valAllPart) + np.square(aroAllPart)), axis=0) / len(X)
    spread = pd.DataFrame(spread)
    return spread
       
#%% Raster plot for representing stable and transitory emotional states

cmap = plt.get_cmap('gist_heat_r', 2)
cmap.set_under('gray')
fig, ax = plt.subplots(figsize = (12,8))
ax = sns.heatmap(accBinary.T, cmap=cmap,cbar_kws={"ticks":[0,1]})
cbar = ax.collections[0].colorbar
cbar.outline.set_edgecolor('black') # Set the color of the boundary
cbar.outline.set_linewidth(1.5)    # Set the width of the boundary
ax.set_facecolor("none")
for _, spine in ax.spines.items():
    spine.set_visible(True)
    spine.set_linewidth(1)
    spine.set_edgecolor('black')

ax.set_xticks([614,1668,2094,2561,3441,4881,5894])
ax.set_xticklabels([46, 125, 157, 192, 258, 366, 442], fontsize = 20, rotation = 30)

ax.set_yticks(range(1, accBinary.shape[1], 5))
ax.set_yticklabels([x for x in range(1, accBinary.shape[1], 5)], fontsize = 20, rotation = 0)

ax.set_xlabel("Time", fontsize = 22)
ax.set_ylabel("Participants", fontsize = 22, labelpad = 10)

plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/rasterplot_orginal46part.png", format = 'png', dpi = 300, transparent=True)
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/rasterplot_orginal46part.svg", format = 'svg', dpi = 300, transparent=True)
# rect = patches.Rectangle((614,0), 70, 51, linewidth = .5, edgecolor = 'red', fill = False)
# ax.add_patch(rect)

#For GLM design
import matplotlib as mpl

mpl.rcParams["svg.fonttype"] = "none"

label_size = 10
tick_size = 7

cmap = plt.get_cmap('gist_heat_r', 2)
cmap.set_under('gray')
fig, ax = plt.subplots(figsize = (18,5))
#fig, ax = plt.subplots(figsize = (3.54, 2.2), constrained_layout=True)

ax = sns.heatmap(accBinary.T, cmap=cmap,cbar_kws={"ticks":[0,1]})
cbar = ax.collections[0].colorbar
cbar.outline.set_edgecolor('black') # Set the color of the boundary
cbar.outline.set_linewidth(1)    # Set the width of the boundary
ax.set_facecolor("none")
for _, spine in ax.spines.items():
    spine.set_visible(True)
    spine.set_linewidth(0.5)
    spine.set_edgecolor('black')
    
ax.set_xticks([614,1668,2094,2561,3441,4881,5894])
ax.set_xticklabels([46, 125, 157, 192, 258, 366, 442], fontsize = tick_size, rotation = 30)

ax.set_yticks(range(1, accBinary.shape[1], 5))
ax.set_yticklabels([x for x in range(1, accBinary.shape[1], 5)], fontsize = tick_size, rotation = 0)

ax.set_xlabel("Time", fontsize = label_size)
ax.set_ylabel("Participants", fontsize = label_size)

plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/rasterplot_GLM.png", format = 'png', dpi = 300, transparent=True)
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/rasterplot_GLM.svg", format = 'svg', dpi = 300, transparent=True)


#%% # Extracting relevant latencies

normLatency = []

normLatency = latency_scores.iloc[:, [1,2,3,4,5,6,7]].T

#%% Violin plot for the distribution of normalized latency values

friedman_stat, friedman_p = friedmanchisquare(*[normLatency.iloc[row,:] for row in range(normLatency.shape[0])])
print(f"Friedman test: chi2 = {friedman_stat:.3f}, p = {friedman_p:.4f}")

conditions = normLatency.shape[0]
comparisons = list(combinations(range(conditions), 2))
p_values = []
labels = []

for i,j in comparisons:
    stat, p_val = wilcoxon(normLatency.iloc[:,i], normLatency.iloc[:,j])
    p_values.append(p_val)
    labels.append(f"{i+1} vs {j+1}")
rejected, p_corrected,_,_ = multipletests(p_values, method='holm')
for label, p_val, p_corr, rej in zip(labels, p_values, p_corrected, rejected):
    print(f"{label}: raw p = {p_val:.4f}, corrected p = {p_corr:.4f}, significant = {rej}")

friedmanPostHoc = pd.DataFrame([labels, p_values, p_corrected, rejected]).T
friedmanPostHoc.columns = ['Grouping', 'Original P', 'Corrected P', 'Significance']
friedmanPostHoc.to_csv('/home/cbdl/Desktop/behaviourAnalysis/figures/FriedmanChiResults.csv', index = False)

#Plot

sns.set_style('ticks')
fig, ax = plt.subplots(figsize=(16, 10))

props = dict(boxstyle = 'round', facecolor = 'wheat', alpha = 0.8)
friedmanResults = f"Friedman test: chi2 = {friedman_stat:.3f}, p = {friedman_p:.4f}"

ax.text(1.07, 1, friedmanResults, transform = ax.transAxes, fontsize = 20, verticalalignment = 'top', bbox=props)
ax.text(1.07, 0.9, friedmanPostHoc, transform = ax.transAxes, fontsize = 16, verticalalignment = 'top', bbox=props)

sns.violinplot(normLatency.T, fill= False, inner= None)
sns.boxplot(normLatency.T, notch = True, fill = False, width = 0.7)
sns.pointplot(normLatency.T, estimator='median', errorbar = None, color='black')

plt.xticks([y for y in range(normLatency.shape[0])], 
              labels=[f'T{x}' for x in range(1,normLatency.shape[0]+1)],
              fontsize = 18, rotation = 0)
plt.yticks(fontsize = 18)
plt.xlabel('Transitions', fontsize = 22)
plt.ylabel('Emotional Inertia (sec)', fontsize = 22)
plt.title('Variation of emotional inertia across various Ragas', fontsize = 24)

plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/variationLatency_violinplot_46Part.png", format = 'png', dpi = 600, transparent=True, bbox_inches = "tight")
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/variationLatency_violinplot_46Part.svg", format = 'svg', dpi = 600, transparent=True, bbox_inches = "tight")

#%% Violin plot of the distribution of trait scores

''' For Gold-MSI '''
sns.set_style('ticks')
f, (ax1, ax2, ax3) = plt.subplots(1,3, figsize=(6, 6), gridspec_kw={'width_ratios':[1,1,1]})
sns.despine()
sns.violinplot(scores.iloc[:,0], ax = ax1, fill = False, inner= None, linewidth=4, color = 'orange')
sns.boxplot(scores.iloc[:,0], ax = ax1, fill = False, notch = True, width = 0.2, color = 'darkred')

sns.violinplot(scores.iloc[:,1], ax = ax2, fill = False, inner= None, linewidth=4, color = 'green')
sns.boxplot(scores.iloc[:,1], ax = ax2, fill = False, notch = True, width = 0.2, color = 'darkred')

sns.violinplot(scores.iloc[:,2], ax = ax3, fill = False, inner= None, linewidth=4, color = 'indigo')
sns.boxplot(scores.iloc[:,2], ax = ax3, fill = False, notch = True, width = 0.2, color = 'darkred')

xlabels = ['Emotionality \nscores', 'Perceptual \nability', 'Musical \nTraining']
for i, ax in enumerate([ax1, ax2, ax3]):
    ax.set_xticks([])
    tl = ax.get_yticklabels()
    ax.set_yticklabels(tl, fontsize = 16)
    ax.set_ylabel('')
    ax.set_xlabel(xlabels[i], fontsize = 20)

f.tight_layout()

f.supxlabel('Goldsmith Musical Sophistication Index scores', fontsize = 22, y = -0.05)
f.supylabel('Participant scores', fontsize = 22, x = -0.07)
#plt.title('Various musical abilities captured using the Goldsmith Musical Sophistication index', fontsize = 24, fontstyle = 'oblique')
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/MSIGoldScores_ViolinPlot_46Part.png", format = 'png', dpi = 600, transparent=True, bbox_inches = "tight")
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/MSIGoldScores_ViolinPlot_46Part.svg", format = 'svg', dpi = 600, transparent=True, bbox_inches = "tight")

''' For BDI and GAD7 '''
sns.set_style('ticks')
f, (ax1, ax2) = plt.subplots(1,2, figsize=(6, 6), gridspec_kw={'width_ratios':[1,1]})
sns.despine()
sns.violinplot(scores.iloc[:,3], ax = ax1, fill = False, inner= None, linewidth=4, color = 'orange')
sns.boxplot(scores.iloc[:,3], ax = ax1, fill = False, notch = True, width = 0.2, color = 'darkred')

sns.violinplot(scores.iloc[:,4], ax = ax2, fill = False, inner= None, linewidth=4, color = 'green')
sns.boxplot(scores.iloc[:,4], ax = ax2, fill = False, notch = True, width = 0.2, color = 'darkred')

xlabels=["Beck's Depression \nInventory", 'GAD-7 \nSeverity score']
for i, ax in enumerate([ax1, ax2]):
    ax.set_xticks([])
    tl = ax.get_yticklabels()
    ax.set_yticklabels(tl, fontsize = 16)
    ax.set_ylabel('')
    ax.set_xlabel(xlabels[i], fontsize = 20)

f.tight_layout()

f.supxlabel('Neuropsychiatric trait measures', fontsize = 22, y = -0.07)
f.supylabel('Participant scores', fontsize = 22, x = -0.04)
#plt.title('Various musical abilities captured using the Goldsmith Musical Sophistication index', fontsize = 24, fontstyle = 'oblique')
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/BDI-GADScores_ViolinPlot_46Part.png", format = 'png', dpi = 600, transparent=True, bbox_inches = "tight")
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/BDI-GADScores_ViolinPlot_46Part.svg", format = 'svg', dpi = 600, transparent=True, bbox_inches = "tight")


#%% Comparison between Emotional Spread and Shifts as a measure of emotionality

 # Cummulative emotional spread
volume = calcSpread(valAllPart, aroAllPart)
volume = pd.DataFrame(np.log2(volume+1))
volume.columns = ['Emotional spread']

#zscore volume
#volume = (volume - volume.mean()) / volume.std()

 # Cumulative shifts in emotional space
shifts = np.count_nonzero(accBinary, axis = 0)
shifts = pd.DataFrame(shifts)
shifts.columns = ['Emotional shifts']

#zscore shifts
#shifts = (shifts - shifts.mean()) / shifts.std()

# Ensure the number of participants (rows) match
if scores.shape[0] != shifts.shape[0]:
    raise ValueError("Mismatch in number of participants between behavioral scores and sum_ed!")

# Combine into a single DataFrame
data = pd.concat([scores, shifts], axis=1)

# Extract column names
behavioral_scores = scores.columns.tolist()
shifts_var = shifts.columns[0]  # Assuming sum_ed has a single column

''' Plot 1 '''

# Combined plot for measure vs emotionality
fig, (ax1, ax2) = plt.subplots(1,2, figsize=(18, 6))

correlation, _ = spearmanr(volume.iloc[:,0], scores.iloc[:,0])
p_value = permutedSpearmanP(volume.iloc[:,0], scores.iloc[:,0]).pvalue

line_color = 'red' if p_value < 0.05 else 'skyblue'
p_label = f"Spearman rho = {correlation:.2f}, p = {p_value:.3f}" + (" *" if p_value < 0.05 else "")
sns.regplot(x=scores.iloc[:,0], y=volume, color=line_color, scatter_kws={'s': 50}, line_kws={'linewidth': 2}, ax=ax1)
ax1.set_xlabel("Emotional Engagement scores (a.u.)", fontsize = 22)
ax1.set_ylabel("Emotional Spread (a.u.)", fontsize = 22)
ax1.set_title(p_label, fontsize = 22)
ax1.tick_params(axis='both', which='major', labelsize=16) 

correlation, _ = spearmanr(shifts.iloc[:,0], scores.iloc[:,0])
p_value = permutedSpearmanP(shifts.iloc[:,0], scores.iloc[:,0]).pvalue

line_color = 'red' if p_value < 0.05 else 'blue' if p_value < 0.1 else 'gray'
p_label = f"Spearman rho = {correlation:.2f}, p = {p_value:.3f}" + (" *" if p_value < 0.05 else "")
sns.regplot(x=scores.iloc[:,0], y=shifts, color=line_color, scatter_kws={'s': 50}, line_kws={'linewidth': 2}, ax=ax2)
ax2.set_xlabel("Emotional Engagement scores (a.u.)", fontsize = 22)
ax2.set_ylabel("Emotional shifts", fontsize = 22)
ax2.set_title(p_label, fontsize = 22)
ax2.tick_params(axis='both', which='major', labelsize=16) 

plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/ComparisonSpreadvsShifsts.png", format = 'png', dpi = 600, transparent=True)
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/ComparisonSpreadvsShifsts.svg", format = 'svg', dpi = 600, transparent=True)

#%% # Correlation of BDI and Anxiety with latency of transition from Happy to Sad

# H_SLat calculation
H_SLat = pd.DataFrame(pd.DataFrame.median(normLatency.iloc[[2,5],:], axis=0))
H_SLat.columns = ['Response latency']

# Ensure the number of participants (rows) match
if scores.shape[0] != H_SLat.shape[0]:
    raise ValueError("Mismatch in number of participants between behavioral scores and sum_ed!")

# Combine into a single DataFrame
data = pd.concat([scores, H_SLat], axis=1)

# Extract column names
behavioral_scores = scores.columns.tolist()
sum_ed_var = H_SLat.columns[0]  # Assuming sum_ed has a single column

# Create subplots
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes = axes.flatten()

fig.suptitle("Correlation between neuropsychiatric scores \nand median response latencies in H-L valence transitions", fontsize = 28, c = "black", fontname = "serif", ha = "center", ma = "center")

# Plot each behavioral score against sum_ed
for i, score_name in enumerate(behavioral_scores):
    correlation, _ = spearmanr(data[score_name], data[sum_ed_var])
    p_value = permutedSpearmanP(data[score_name], data[sum_ed_var]).pvalue
    line_color = 'red' if p_value < 0.05 else 'skyblue'
    scatter_color = 'red' if p_value < 0.05 else 'black'
    p_label = f"r = {correlation:.2f}, p = {p_value:.3f}" + (" *" if p_value < 0.05 else "")
    sns.regplot(x=data[score_name], y=data[sum_ed_var], color=line_color, scatter_kws={'s': 50, "color":scatter_color}, line_kws={'linewidth': 2}, ax=axes[i])
    axes[i].set_xlabel(score_name+(" (a.u.)"), fontsize = 20)
    axes[i].set_ylabel(sum_ed_var+(" (sec)"), fontsize = 20)
    axes[i].set_title(p_label, fontsize = 18)
    # axes[i].grid(True)

# Remove empty subplot if needed
if len(behavioral_scores) < len(axes):
    fig.delaxes(axes[-1])

plt.tight_layout()

plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/corr_Trait_medianLatency_H2S_46part.png", format = 'png', dpi = 600, transparent=True)
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/corr_Trait_medianLatency_H2S_46part.svg", format = 'svg', dpi = 600, transparent=True)

#%% # Correlation of BDI and Anxiety with median latency of transition from Sad to Happy

# S_HLat calculation
S_HLat = pd.DataFrame(pd.DataFrame.median(normLatency.iloc[[4, 6],:], axis=0))
S_HLat.columns = ['Response latency']

#zscore
#S_HLat = (S_HLat - S_HLat.mean()) / S_HLat.std()

scores = scores.rename(columns={'Emotionality': 'Emotional engagement score', 'Perceptual ability': 'Perceptual ability score'
                                ,'Musical training': 'Musical training score'})

# Ensure the number of participants (rows) match
if scores.shape[0] != S_HLat.shape[0]:
    raise ValueError("Mismatch in number of participants between behavioral scores and sum_ed!")

# Combine into a single DataFrame
data = pd.concat([scores, S_HLat], axis=1)

# Extract column names
behavioral_scores = scores.columns.tolist()
sum_ed_var = S_HLat.columns[0]  # Assuming sum_ed has a single column

# Create subplots
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
axes = axes.flatten()

#fig.subtitle("Correlation between mental health score \nand emotional reactivity of L-H valence transition", fontsize = 28, c = "black", fontname = "serif", ha = "center", ma = "center")

# Plot each behavioral score against sum_ed
for i, score_name in enumerate(behavioral_scores):
    correlation, _ = spearmanr(data[score_name], data[sum_ed_var])
    p_value = permutedSpearmanP(data[score_name], data[sum_ed_var]).pvalue
    line_color = 'red' if p_value < 0.05 else 'skyblue'
    scatter_color = 'red' if p_value < 0.05 else 'black'
    p_label = f"r = {correlation:.2f}, p = {p_value:.3f}" + (" *" if p_value < 0.05 else "")
    sns.regplot(x=data[score_name], y=data[sum_ed_var], color=line_color, scatter_kws={'s': 50, "color":scatter_color}, line_kws={'linewidth': 2}, ax=axes[i])
    axes[i].set_xlabel(score_name+" (a.u.)", fontsize = 24)
    axes[i].set_ylabel(sum_ed_var+" (sec)", fontsize = 24)
    axes[i].set_title(p_label, fontsize = 24)
    axes[i].tick_params(axis='both', which='major', labelsize=16) 
    # axes[i].grid(True)

# Remove empty subplot if needed
if len(behavioral_scores) < len(axes):
    fig.delaxes(axes[-1])

plt.tight_layout()

plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/corr_Trait_medianLatency_S2H_46part.png", format = 'png', dpi = 600, transparent=True)
plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/corr_Trait_medianLatency_S2H_46part.svg", format = 'svg', dpi = 600, transparent=True)

#%% # Multiple Linear Regression to remove the effect of other trait features 

scoresLabel = ["Emotional engagement score", "Perceptual ability score", "Musical training score", "Beck's depression inventory", "GAD severity score"]
scores.columns = scoresLabel

S_HLat = pd.DataFrame(pd.DataFrame.mean(normLatency.iloc[[4,6],:], axis=0))
S_HLat.columns = ['Median latency']
data = pd.concat([S_HLat,scores], axis=1)

Y = data.iloc[:,0]
X = data.iloc[:,[4,5,1,2,3]]
#X = data.iloc[:,[4,1,2,3]]

X = sm.add_constant(X)

model = sm.OLS(Y,X).fit(cov_type='HC3')

vif_data = pd.DataFrame()
vif_data["feature"] = X.columns
vif_data["VIF"] = [variance_inflation_factor(X.values, i)
                   for i in range(X.shape[1])]

vif_text = "\n\nVariance Inflation Factors (VIF):\n"
vif_text += vif_data.to_string(index=False, float_format="%.2f")
summary = model.summary().as_text()
full_text = summary + vif_text

print(full_text)

modelSummary = open("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/modelSummary.txt",'w')
modelSummary.write(full_text)
modelSummary.close()

fig, ax = plt.subplots(figsize=(10, 6))
ax.text(0.01, 0.05, full_text, fontfamily='monospace', fontsize=12)
ax.axis('off')
plt.tight_layout()

plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/MLRSummaryTable.png', format = 'png', dpi=600, bbox_inches='tight')
plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/MLRSummaryTable.svg', format = 'svg', dpi=600, bbox_inches='tight')


# Get coefficients and confidence intervals
coefs = model.params
conf = model.conf_int()
conf.columns = ['lower', 'upper']
summary_df = pd.concat([coefs, conf], axis=1)
summary_df.columns = ['coef', 'lower', 'upper']
summary_df = summary_df.drop(index='const')  # Drop intercept

# Plot

fig, ax = plt.subplots(figsize=(12, 8))
sns.pointplot(x='coef', y=summary_df.index, data=summary_df, linestyle = "none", markersize = 20)
ax.plot(1.15, 0.009, marker="*", color="r", markersize=10)
plt.errorbar(x=summary_df['coef'], y=summary_df.index,
             xerr=[summary_df['coef'] - summary_df['lower'], summary_df['upper'] - summary_df['coef']],
             fmt='o', color='black', capsize=5)
plt.axvline(0, color='gray', linestyle='--')
plt.title('Regression Coefficients with 95% CI', fontsize = 24)
plt.xticks(fontsize = 20)
plt.yticks(fontsize = 18)
#plt.yticks(["Beck's Depression score", "GAD severity score", "Emotionality", "Perceptual ability", "Musical training"],fontsize = 20)
ax.set_xlabel("")
ax.set_ylabel("")
plt.tight_layout()
# plt.show()

plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/MLRCoefficients.png', format = 'png', dpi=600, bbox_inches='tight', transparent = True)
plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/MLRCoefficients.svg', format = 'svg', dpi=600, bbox_inches='tight', transparent = True)


plt.figure(figsize=(6, 6))
sns.scatterplot(x=model.fittedvalues, y=Y)
plt.plot([Y.min(), Y.max()], [Y.min(), Y.max()], 'r--')  # identity line
plt.xlabel("Predicted latency (sec)", fontsize = 20)
plt.ylabel("Actual latency (sec)", fontsize = 20)
plt.title("Model performance", fontsize = 24)
plt.tight_layout()
# plt.show()

plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/ModelPerformance.png', format = 'png', dpi=600, bbox_inches='tight', transparent = True)
plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/ModelPerformance.svg', format = 'svg', dpi=600, bbox_inches='tight', transparent = True)


fig, ax = plt.subplots(figsize=(14, 8))
fig = sm.graphics.plot_partregress_grid(model, fig = fig)
# fig.tight_layout(pad=1.0)
ax.set_frame_on(False)
# plt.show()

plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/PartialRegressionPlots.png', format = 'png', dpi=600, bbox_inches='tight', transparent = True)
plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/PartialRegressionPlots.svg', format = 'svg', dpi=600, bbox_inches='tight', transparent = True)


VIF = vif_data.iloc[[1,2,3,4,5],:]
plt.figure(figsize=(8, 5))
sns.barplot(x='VIF', y='feature', data=VIF.sort_values('VIF', ascending=False))
plt.axvline(5, color='red', linestyle='--')
plt.title("Variance Inflation Factors (VIF)", fontsize = 24)
plt.ylabel("")
plt.xlabel("")
plt.tight_layout()
# plt.show()

plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/VIFPlot.png', format = 'png', dpi=600, bbox_inches='tight', transparent = True)
plt.savefig('/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/mlr/VIFPlot.svg', format = 'svg', dpi=600, bbox_inches='tight', transparent = True)


#%% Permutation test to check for the significance of the predictor variable

def permutation_test(X, Y, confounders, n_permutations=10000):
    model = LinearRegression().fit(np.column_stack([X, confounders]), Y)
    observed_coef = model.coef_[0]  # coefficient of X

    perm_coefs = []
    for _ in range(n_permutations):
        Y_perm = np.random.permutation(Y)
        perm_model = LinearRegression().fit(np.column_stack([X, confounders]), Y_perm)
        perm_coefs.append(perm_model.coef_[0])

    p_value = (np.sum(np.abs(perm_coefs) >= np.abs(observed_coef)) + 1) / (n_permutations + 1)
    return p_value


Y = data.iloc[:,0]
X = data.iloc[:,[4]]
conf = data.iloc[:,[5,1,2,3]]

p_perm = permutation_test(X, Y, conf)
print("Permutation p-value:", p_perm)

#%% PLoting all participant response and mean in a single plot - BY ST
label_size = 10
tick_size = 7

time = np.array([round(x*0.075,2) for x in range(6841)])

#Smoothened Mean valence and its sd
meanV = pd.DataFrame(np.mean(valAllPart, axis=1))
sd_valence = np.std(valAllPart, axis=1)
mean_valence = savgol_filter(meanV.iloc[:,0], window_length=360, polyorder=3)


#Smoothened Mean valence and its sd
meanA = pd.DataFrame(np.mean(aroAllPart, axis=1))
sd_arousal = np.std(aroAllPart, axis=1)
mean_arousal = savgol_filter(meanA.iloc[:,0], window_length=360, polyorder=3)



# PLOT - MEAN Time series - Valence and arousal separate
#fig, axes = plt.subplots(2, 1, figsize=(10, 9))
fig, axes = plt.subplots(2, 1, figsize=(2.9, 3.5), dpi=600, constrained_layout=True)

# continuous mean Valence plot
for col in valAllPart.columns:
    axes[0].plot(time, valAllPart[col], color="grey", linewidth=0.4, alpha=0.3, zorder=1)
axes[0].plot(time, mean_valence, color="blue", linewidth=1.2)
axes[0].fill_between(time, mean_valence - sd_valence, mean_valence + sd_valence,
                     color="blue", alpha=0.2)

axes[0].tick_params(axis='both', labelsize=tick_size)
axes[0].set_xlabel("Time $(sec)$", fontsize = label_size)
axes[0].set_ylabel("Mean Valence\n (continuous ratings)", fontsize = label_size)
axes[0].axhline(0, linestyle='--', linewidth=0.8, alpha=0.6, color='grey')
axes[0].set_ylim(-1, 1) 
axes[0].axvline(46 , linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[0].axvline(125, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[0].axvline(157, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[0].axvline(192, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[0].axvline(258, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[0].axvline(366, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[0].axvline(442, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[0].axvline(513, linewidth=0.8, alpha=0.5, color='black', ls='-.')


# continuous mean arousal plot
for col in aroAllPart.columns:
    axes[1].plot(time, aroAllPart[col], color="grey", linewidth=0.4, alpha=0.3, zorder=1)
axes[1].plot(time, mean_arousal, color="red", linewidth=1.2)
axes[1].fill_between(time, mean_arousal - sd_arousal, mean_arousal + sd_arousal,
                     color="red", alpha=0.2)

axes[1].tick_params(axis='both', labelsize=tick_size)
axes[1].set_xlabel("Time $(sec)$", fontsize = label_size)
axes[1].set_ylabel("Mean Arousal\n (continuous ratings)", fontsize = label_size)
axes[1].axhline(0, linestyle='--', linewidth=0.8, alpha=0.6, color='grey')
axes[1].set_ylim(-1, 1) 
axes[1].axvline(46 , linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[1].axvline(125, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[1].axvline(157, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[1].axvline(192, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[1].axvline(258, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[1].axvline(366, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[1].axvline(442, linewidth=0.8, alpha=0.5, color='black', ls='-.')
axes[1].axvline(513, linewidth=0.8, alpha=0.5, color='black', ls='-.')

#plt.tight_layout()

#plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/continuous_meanRatingsPlot.png", format = 'png', dpi = 400, transparent=True)
#plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/continuous_meanRatingsPlot.svg", format = 'svg', dpi = 400, transparent=True)

#%% Discrete and Continuous curves with correlation - EDITED BY ST

import matplotlib.pyplot as plt
import matplotlib as mpl

mpl.rcParams["svg.fonttype"] = "none"

label_size = 10
tick_size = 7

fig, axes = plt.subplots(
    1, 2,
    figsize=(6.7, 2.3),
    dpi=600,
    constrained_layout=True
)


# LEFT: VALENCE
ax = axes[0]

observedV = np.mean(valAllPart, axis=1)
expectedV = expCurve_discreteV
sagolV = savgol_filter(observedV, window_length=360, polyorder=3)

corrV, _ = spearmanr(sagolV, expectedV)
pV = permutedSpearmanP(
    pd.DataFrame(sagolV),
    pd.DataFrame(expectedV)
).pvalue

pV = float(pV.item())

textV = (
    f"$Spearman(r)$={corrV:.4f}\n"
    f"$p$={pV:.4f}"
)

ax.plot(time, expectedV, linewidth=1, color='darkred', linestyle='--')
ax.scatter(time, observedV, s=0.9, alpha=0.3, color='orchid')
ax.plot(time, sagolV, linewidth=1, color='seagreen')

ax.set_title("Valence", fontsize=label_size, pad=6)
ax.set_xlabel("Time (sec)", fontsize=label_size)
ax.set_ylabel("Ratings", fontsize=label_size)
ax.tick_params(axis='both', labelsize=tick_size)

ax.set_ylim(-0.5, 0.4)
ax.axhline(0, linestyle='--', linewidth=0.6, alpha=0.5, color='grey')
ax.axvline(46 , linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(125, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(157, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(192, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(258, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(366, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(442, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(513, linewidth=0.6, alpha=0.5, color='black', ls='-.')

# Bottom-left stats
ax.text(
    0.02, 0.05,
    textV,
    transform=ax.transAxes,
    fontsize=tick_size,
    ha='left',
    va='bottom',
    bbox=dict(boxstyle='round',
              facecolor='wheat',
              edgecolor='none',
              alpha=0.4)
)


# RIGHT: AROUSAL
ax = axes[1]

observedA = np.mean(aroAllPart, axis=1)
expectedA = expCurve_discreteA
sagolA = savgol_filter(observedA, window_length=360, polyorder=3)

corrA, _ = spearmanr(sagolA, expectedA)
pA = permutedSpearmanP(
    pd.DataFrame(sagolA),
    pd.DataFrame(expectedA)
).pvalue

pA = float(pA.item())

textA = (
    f"$Spearman(r)$={corrA:.4f}\n"
    f"$p$={pA:.4f}"
)

ax.plot(time, expectedA, linewidth=1, color='darkred', linestyle='--')
ax.scatter(time, observedA, s=0.9, alpha=0.3, color='orchid')
ax.plot(time, sagolA, linewidth=1, color='seagreen')

ax.set_title("Arousal", fontsize=label_size, pad=6)
ax.set_xlabel("Time (sec)", fontsize=label_size)
ax.tick_params(axis='both', labelsize=tick_size)

ax.set_ylim(-0.5, 0.4)
ax.axhline(0, linestyle='--', linewidth=0.6, alpha=0.5, color='grey')
ax.axvline(46 , linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(125, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(157, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(192, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(258, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(366, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(442, linewidth=0.6, alpha=0.5, color='black', ls='-.')
ax.axvline(513, linewidth=0.6, alpha=0.5, color='black', ls='-.')

# Bottom-right stats
ax.text(
    0.98, 0.95,
    textA,
    transform=ax.transAxes,
    fontsize=tick_size,
    ha='right',
    va='top',
    bbox=dict(boxstyle='round',
              facecolor='wheat',
              edgecolor='none',
              alpha=0.4)
)


# Shared Legend 
fig.legend(
    ["Discrete", "Continuous", "Smoothed-Continuous"],
    fontsize=8,
    markerscale=8,
    loc="upper center",
    ncol=3,
    frameon=True,
    bbox_to_anchor=(0.5, 1.14)  
)

#plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/observedVexpectedResponseValenceArousal.png", format = 'png', dpi = 400, transparent=True, bbox_inches="tight")
#plt.savefig("/home/cbdl/Desktop/behaviourAnalysis/figures/observedVexpectedResponseValenceArousal.svg", format = 'svg', dpi = 400, transparent=True, bbox_inches="tight")


#%% HEATMAP/ DENSITY PLOT - ST
import os
import glob
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.ticker import FormatStrFormatter


mpl.rcParams["svg.fonttype"] = "none"

label_size = 10
tick_size = 7

# Set folder path
folder_path = "/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/DownSamTRt"

headers = ['time', 'valence', 'arousal', 'intensity','displacement', 'velocity', 'acceleration', 'jerk']

files = glob.glob(os.path.join(folder_path, "*.csv"))

data_list = {}

for file in files:
    df = pd.read_csv(file, header=None)
    df.columns = headers[:len(df.columns)]
    data_list[os.path.basename(file)] = df

all_data = pd.concat([df[['valence', 'arousal']] for df in data_list.values()], ignore_index=True)

filtered_data = all_data[(all_data['valence'] != 0) & (all_data['arousal'] != 0)]
zero_data = all_data[(all_data['valence'] == 0) | (all_data['arousal'] == 0)]


fig, ax = plt.subplots(figsize=(3.5, 2.7), dpi=400, constrained_layout=True)

# Create KDE and store returned object
kde = sns.kdeplot(
    data=filtered_data,
    x='valence',
    y='arousal',
    fill=True,
    cmap='Blues',
    levels=9,
    #alpha=0.9,
    thresh=0,
    ax=ax)

cbar = fig.colorbar(kde.collections[0], ax=ax)
cbar.set_label("Response Density", fontsize=tick_size, rotation=270, labelpad=10)
cbar.ax.tick_params(labelsize=5) 
cbar.ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))

# Plot zero points
#plt.scatter(zero_data['valence'],zero_data['arousal'], color='grey', alpha=0.4, s=10)
plt.scatter(
    zero_data['valence'],
    zero_data['arousal'],
    marker='o',             # circle
    facecolors='none',
    edgecolors='#9e9e9e',
    alpha=0.01,
    s=15
)

ax.set_xlabel("Valence", fontsize=label_size)
ax.set_ylabel("Arousal", fontsize=label_size)

ax.tick_params(labelsize=tick_size)

# Save figure
#output_path = "/home/cbdl/Desktop/behaviourAnalysis/figures/forPaper/allResp_heatmap.svg"
#plt.savefig(output_path, dpi=400, transparent=True)

plt.show()

