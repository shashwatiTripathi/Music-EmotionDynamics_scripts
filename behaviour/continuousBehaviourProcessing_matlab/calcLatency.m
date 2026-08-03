function ind_lat = calcLatency(accBinary, actualFrame, timeBin, divide, duration, limit)

    % Initialise empty array
    ind_lat = zeros(8,width(accBinary));
    
    % List of raga indices
    t_ind = actualFrame;
    % t_ind = [1,39,105,132,161,216,306,369];

    % Initialise loop across participants
    for i = 1:width(accBinary)
    
        % Loop to index out raga indices and generate raga specific time frames
        for k = 1:8
        
            % For the first index there isn't a need to account for runovers
            if k==1
                for j = t_ind(k):(t_ind(k+1)-1)
                    % Check if the time point is a transition point or not
                    if accBinary(j,i) == 1
                        if divide == true
                            ind_lat(k,i) = (((j-t_ind(k))+1)*timeBin)/duration(k);
                            if limit == true
                                if ind_lat(k,i) > 32 
                                    ind_lat(k,i) = 0; 
                                end
                            end
                        else
                            ind_lat(k,i) = ((j-t_ind(k))+1)*timeBin;
                            if limit == true
                                if ind_lat(k,i) > 32 
                                    ind_lat(k,i) = 0; 
                                end
                            end
                        end
                        break
                    end
                end
            
            % Loop from the second last raga index to the end
            elseif k==8
                    % Chcek if the 8th index timepoint and timepoint+1 is a transition point
                    if accBinary(t_ind(k),i)==1 || accBinary(t_ind(k)+1,i)==1
                    % Find the next closest which is a non-transition index
                        % If Kth index is a transition point
                        if accBinary(t_ind(k),i)==1
                            for j = t_ind(k):length(accBinary)
                                % The closest non-transition index becomes
                                % the new starting point.
                                if accBinary(j,i) == 0
                                    newInd = j;
                                    break
                                end
                            end
                        % If (K+1)th index is a transition point
                        elseif accBinary(t_ind(k)+1,i)==1
                            for j = t_ind(k)+1:length(accBinary)
                                % The closest non-transition index becomes
                                % the new starting point.
                                if accBinary(j,i) == 0
                                    newInd = j;
                                    break
                                end
                            end
                        end
                        
                        % Search from this new index for the closest
                        % transition point. 
                        for j = newInd:length(accBinary)
                            if accBinary(j,i)==1
                                if divide == true
                                    ind_lat(k,i) = (((j-t_ind(k))+1)*timeBin)/duration(k);
                                    if limit == true
                                        if ind_lat(k,i) > 32 
                                            ind_lat(k,i) = 0; 
                                        end
                                    end

                                else
                                    ind_lat(k,i) = ((j-t_ind(k))+1)*timeBin;
                                    if limit == true
                                        if ind_lat(k,i) > 32 
                                            ind_lat(k,i) = 0; 
                                        end
                                    end
                                end
                                break
                            end
                        end
                    
                    % If the Kth and (K+1)th index are not transition
                    % points, directly move to calculating latency.
                    else 
                        for j = t_ind(k):length(accBinary)
                            if accBinary(j,i) == 1
                                if divide == true
                                    ind_lat(k,i) = (((j-t_ind(k))+1)*timeBin)/duration(k);
                                    if limit == true
                                        if ind_lat(k,i) > 32 
                                            ind_lat(k,i) = 0; 
                                        end
                                    end
                                else
                                    ind_lat(k,i) = ((j-t_ind(k))+1)*timeBin;
                                    if limit == true
                                        if ind_lat(k,i) > 32 
                                            ind_lat(k,i) = 0; 
                                        end
                                    end
                                end
                                break
                            end
                        end
                    end
    
            % For other indices
            else
                % Check if the 8th index timepoint and timepoint+1 is a transition point
                if accBinary(t_ind(k),i)==1 || accBinary(t_ind(k)+1,i)==1
                % Find the next closest which is a non-transition index
                    % If Kth index is a transition point
                    if accBinary(t_ind(k),i)==1
                        for j = t_ind(k):t_ind(k+1)
                            % The closest non-transition index becomes
                            % the new starting point.
                            if accBinary(j,i) == 0
                                newInd = j;
                                break
                            end
                        end
                    % If (K+1)th index is a transition point    
                    elseif accBinary(t_ind(k)+1,i)==1
                        for j = t_ind(k)+1:t_ind(k+1)
                            % The closest non-transition index becomes
                            % the new starting point.
                            if accBinary(j,i) == 0
                                newInd = j;
                                break
                            end
                        end
                    end

                    % Search from this new index for the closest
                    % transition point. 
                    for j = newInd:t_ind(k+1)
                        if accBinary(j,i)==1
                            if divide == true
                                ind_lat(k,i) = (((j-t_ind(k))+1)*timeBin)/duration(k);
                                if limit == true
                                    if ind_lat(k,i) > 32 
                                        ind_lat(k,i) = 0; 
                                    end
                                end
                            else
                                ind_lat(k,i) = ((j-t_ind(k))+1)*timeBin;
                                if limit == true
                                    if ind_lat(k,i) > 32 
                                        ind_lat(k,i) = 0; 
                                    end
                                end
                            end
                            break
                        end
                    end

                % If the Kth and (K+1)th index are not transition
                % points, directly move to calculating latency.
                else 
                    for j = t_ind(k):t_ind(k+1)
                        if accBinary(j,i) == 1
                            if divide == true
                                ind_lat(k,i) = (((j-t_ind(k))+1)*timeBin)/duration(k);
                                if limit == true
                                    if ind_lat(k,i) > 32 
                                        ind_lat(k,i) = 0; 
                                    end
                                end

                            else
                                ind_lat(k,i) = ((j-t_ind(k))+1)*timeBin;
                                if limit == true
                                    if ind_lat(k,i) > 32 
                                        ind_lat(k,i) = 0; 
                                    end
                                end
                            end
                            break
                        end
                    end
                end
            end
        end
    end
end