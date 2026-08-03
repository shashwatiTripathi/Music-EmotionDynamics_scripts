%Original code written by Austin EDITED BY shashwati
%Crosschecking and finalizing all functions

%%
clear;clc
% Assign folder name based on increment (incmt) size
folderName = 'SixteenthTRt'; %TRt or SixteenthTRt
incmt = 0.075; %1.2 or 0.075
destFolder = '/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/';

%% Preprocessing the raw data and Calculating Kinematics

% Location of raw files
myFolder = '/home/cbdl/Desktop/behaviourAnalysis/behaviourData/behaviourRaw/rawTS/';

% Location where processed files are saved
destFin = [destFolder 'DownSam' folderName '/'];

% Complete processing of the behavioural data including downsampling, deadzoning and
% rescaling across participants
behavProcess(myFolder,'sub*.log', destFin, 513, incmt, true, true, false, 0.1, 3, 4, +1, -1, +450, -450) %0.075 or 1.2 for step size change; writes files

% Caluclate the kinematics for all enteries in the data while thresholding
% displacement at specified value
calcKinematics(destFin,'sub*.csv',2,3,1,4,5,6,7,8); %Writes files

%% Loading variables and behaviour scores

% Location where processed files are saved
destFin = [destFolder 'DownSam' folderName '/'];
%Load all variables from all participant data
[valence, arousal, intensity, displacement, time, velocity, acceleration, jerk] = disFeat_Exact(destFin,'sub*.csv',2,3,4,5,1,6,7,8);

%writematrix(valence,'/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/valence_SixteenthTRt.csv','WriteMode','overwrite');
%writematrix(arousal,'/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/arousal_SixteenthTRt.csv','WriteMode','overwrite');

%Load behaviour scores
behavScore = readmatrix("/home/cbdl/Desktop/behaviourAnalysis/behaviourData/behav_scores.csv", NumHeaderLines=1);

%% Binarised acceleration 
% Change SixteenthTRt and TRt as per need
%writematrix(acceleration,fullfile(destFolder, ['acceleration_' folderName '.csv']),'WriteMode','overwrite'); %add neural suffix while processing and saving data for 51 participants

accBinary = binarizeAcc(acceleration, true, false, 2); %2SD threshold for binarization of acceleration
%writematrix(accBinary',fullfile(destFolder, ['accBinarised_' folderName '.csv']),'WriteMode','overwrite'); %add neural suffix while processing and saving data for 51 participants
figure()
imagesc(accBinary')

%accBinary = readmatrix("/home/cbdl/Desktop/neuralAnalysis/accBinarised_TRt_neural.csv", NumHeaderLines=1);

%% Find the timepoints and framepoints of shift
ragaTime  = [46, 125, 157, 192, 258, 366, 442];
[actualBoundary, actualFrame] = timepointCalc(ragaTime, incmt, 513);

%% Calculate latency

duration = [46, 79, 32, 35, 66, 108, 76, 72];
ind_lat = calcLatency(accBinary(:,:), actualFrame, incmt, false, duration, true); %Not normalized to the length of the stimulus, hence divide = False
%writematrix(ind_lat,fullfile(destFolder, ['accLimitedlatencyScores_' folderName 'ime.csv']),'WriteMode','overwrite');

% Correlate with behav score
H_SLat = mean([ind_lat(5,:)', ind_lat(7,:)'], 2);
S_HLat = mean([ind_lat(6,:)', ind_lat(8,:)'], 2);
avgLat = mean(ind_lat, 1)';

raga_ind = 8;
[r, p] = corrcoef(ind_lat(raga_ind,:)', behavScore(:,7)) % Column 7 contains the BDI scores

[r, p] = corrcoef(S_HLat, behavScore(:,7)) % Column 7 contains the BDI scores

[r, p] = corrcoef(S_HLat, sum([behavScore(:,5),behavScore(:,6)], 2)) % Column 7 contains the BDI scores

[r, p] = corrcoef(mean(valence,1), behavScore(:,5)) %sum([behavScore(:,5),behavScore(:,6)], 2)) % Column 7 contains the BDI scores


%% EXPECTED CURVEs

% Creating expected curve using discrete rating (VALENCE) - added values manually (calculated separately)
exp_curveV = ones(actualFrame(9),1);
exp_curveV(actualFrame(1):actualFrame(2)-1,1) = 0.286; 
exp_curveV(actualFrame(2):actualFrame(3)-1,1) = 0.264; 
exp_curveV(actualFrame(3):actualFrame(4)-1,1) = 0.275; 
exp_curveV(actualFrame(4):actualFrame(5)-1,1) = -0.152; 
exp_curveV(actualFrame(5):actualFrame(6)-1,1) = -0.115; 
exp_curveV(actualFrame(6):actualFrame(7)-1,1) = 0.072; 
exp_curveV(actualFrame(7):actualFrame(8)-1,1) = -0.373; 
exp_curveV(actualFrame(8):actualFrame(9),1) = 0.297;

figure(1);plot(time(:,1), exp_curveV);
xline(actualBoundary, 'LineStyle','--','Color','r');
yline(0);
%xlim([-1,1]);
ylim([-0.6,0.6]);

[r,p] = corrcoef(exp_curveV, smooth(mean(valence,2), 0.05))

% Creating expected curve using discrete rating (AROUSAL)
exp_curveA = ones(actualFrame(9),1);
exp_curveA(actualFrame(1):actualFrame(2)-1,1) = -0.409; 
exp_curveA(actualFrame(2):actualFrame(3)-1,1) = -0.036; 
exp_curveA(actualFrame(3):actualFrame(4)-1,1) = -0.086; 
exp_curveA(actualFrame(4):actualFrame(5)-1,1) = -0.304; 
exp_curveA(actualFrame(5):actualFrame(6)-1,1) = 0.137; 
exp_curveA(actualFrame(6):actualFrame(7)-1,1) = -0.061; 
exp_curveA(actualFrame(7):actualFrame(8)-1,1) = -0.068; 
exp_curveA(actualFrame(8):actualFrame(9),1) = 0.057;

figure(2);plot(time(:,1), exp_curveA);
xline(actualBoundary, 'LineStyle','--','Color','r');
yline(0);
%xlim([-1,1]);
ylim([-0.6,0.6]);

[r,p] = corrcoef(exp_curveA, smooth(mean(arousal,2), 0.05))

% Save individual curves and final expected valence curve
writematrix(exp_curveV,"/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/expCurve_Val.csv",'WriteMode','overwrite');
writematrix(exp_curveA,"/home/cbdl/Desktop/behaviourAnalysis/behaviourData/processedBehaviour/expCurve_Ar.csv",'WriteMode','overwrite');


