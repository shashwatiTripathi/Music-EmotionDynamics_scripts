function [actualBoundary, actualFrame] = timepointCalc(timepoints,timeGap, timeStop)
    
    % This is the timescale followed by the data   
    timeFrame = 0:timeGap:timeStop;
    
    % Find the timepoints of shift
    % ragaTime  = [46, 125, 157, 192, 258, 366, 442];
        % This is to calculate the timepoints corresponding to the Raga shift
        % time points

    actualBoundary = zeros(length(timepoints)+2,1);
    for i = 1:length(timepoints)
        [minVal,minInd] = min(abs(timeFrame - timepoints(i)));
        actualBoundary(i+1) = timeFrame(minInd);
    end
    actualBoundary(length(timepoints)+2) = timeFrame(length(timeFrame));
    
    % Find the frame points of shift
        % This is to calculate the frames corresponding to the Raga shift
        % time points
    actualFrame= ones(length(timepoints)+2,1);
    for i = 1:length(timepoints)
        [minVal,minInd] = min(abs(timeFrame - timepoints(i)));
        actualFrame(i+1) = minInd;
    end
    actualFrame(length(timepoints)+2) = length(timeFrame);

end