%% INITIALIZATIONS

clear;
clc;
close all;

robot = load_robot();


%% SINGLE POSITION

%%% Position #1
% pos_fig1 = create_robot_figure();
% q1 = deg2rad([
%     0;
%     0;
%     0
% ]);
% T1 = forward_kinematics(q1, robot);
% plot_robot(T1);
% 
% pos_fig2 = create_robot_figure();
% q2 = inverse_kinematics(T1(1:3,4,6), robot);
% T2 = forward_kinematics(q2, robot);
% plot_robot(T2);
% 
% disp(T1(:,:,6));
% disp(T2(:,:,6));

%%% Random Position
% pos_fig1 = create_robot_figure();
% q1 = random_angles(robot);
% T1 = forward_kinematics(q1, robot);
% plot_robot(T1);
% 
% pos_fig2 = create_robot_figure();
% [q2, succ] = inverse_kinematics(T1(1:3,4,6), robot);
% q2 = q2(1:3, 1);
% T2 = forward_kinematics(q2, robot);
% plot_robot(T2);
% 
% disp(T1(:,:,6));
% disp(T2(:,:,6));
% 
% fprintf("Original Angles:\n");
% disp(rad2deg(q1));
% 
% fprintf("IK Angles: %s\n", string(succ));
% disp(rad2deg(q2));
% 
% fprintf( "Valid Position: %s \n", string( verify_position(T1(1:3,4,5), robot) ) );

%%% Position #2
% pos_fig1 = create_robot_figure();
% q1 = deg2rad([
%     75.2256;
%     29.6251;
%     -110.3858
% ]);
% T1 = forward_kinematics(q1, robot);
% plot_robot(T1);
% 
% pos_fig2 = create_robot_figure();
% [q2, succ] = inverse_kinematics(T1(1:3,4,6), robot);
% q2 = q2(1:3, 1);
% T2 = forward_kinematics(q2, robot);
% plot_robot(T2);
% 
% disp(T1(:,:,6));
% disp(T2(:,:,6));
% 
% fprintf("Original Angles:\n");
% disp(rad2deg(q1));
% 
% fprintf("IK Angles: %s\n", string(succ));
% disp(rad2deg(q2));
% 
% fprintf( "Valid Position: %s \n", string( verify_position(T1(1:3,4,5), robot) ) );


%% ANGLE SWEEP ANIMATION

%%% Animation #1
% an_fig1 = create_robot_figure();
% 
% Q = [
%     linspace(pi/2, -pi/2, 100);
%     linspace(0, pi/2, 100);
%     linspace(0, -pi/2, 100);
% ];
% 
% animate_path("angles", Q, robot);


%% IK TEST

%%% Test #1
% tests = 10^3;
% 
% pos_err = zeros(1,tests);
% failed_verifications = [];
% for i = 1:tests
%     q1 = random_angles(robot);
%     T1 = forward_kinematics(q1, robot);
%     q2 = inverse_kinematics(T1(1:3,4,5), robot);
%     q2 = q2(1:3,1);
% 
%     T2 = forward_kinematics(q2, robot);
% 
%     p1 = T1(1:3,4,5);
%     p2 = T2(1:3,4,5);
% 
%     pos_err(i) = norm(p1 - p2);
% 
%     if(~verify_position(T1(1:3,4,5), robot))
%         failed_verifications(1:3,end+1) = q1;
%     end
% end
% 
% fprintf("Attempts:          : %i \n", tests);
% fprintf("Mean position error: %e m\n", mean(pos_err));
% fprintf("Max position error : %e m\n", max(pos_err));
% fprintf("Std deviation      : %e m\n", std(pos_err));
% fprintf("Failed Attempts    : %i \n", length(failed_verifications));
% 
% histogram(pos_err);
% xlabel("Position Error (m)");
% ylabel("Count");
% 
% for q = failed_verifications
%     disp(rad2deg(q));
% end

%%% Test #2
% tests = 10^3;
% 
% pos_err = [];
% failed_verifications = [];
% 
% for i = 1:tests
%     q1 = random_angles(robot);
%     T1 = forward_kinematics(q1, robot);
%     q2 = inverse_kinematics(T1(1:3,4,5), robot);
% 
%     % if(size(q2, 2) < 2)
%     %     continue;
%     % end
% 
%     for q = q2(:,:)
% 
%         T2 = forward_kinematics(q, robot);
% 
%         p1 = T1(1:3,4,5);
%         p2 = T2(1:3,4,5);
% 
%         pos_err(end+1) = norm(p1 - p2);
% 
%         if(~verify_position(T1(1:3,4,5), robot))
%             failed_verifications(1:3,end+1) = q1;
%         end
% 
%     end
% end
% 
% fprintf("Attempts:          : %i \n", tests);
% fprintf("Mean position error: %e m\n", mean(pos_err));
% fprintf("Max position error : %e m\n", max(pos_err));
% fprintf("Std deviation      : %e m\n", std(pos_err));
% fprintf("Failed Attempts    : %i \n", length(failed_verifications));
% 
% histogram(pos_err);
% xlabel("Position Error (m)");
% ylabel("Count");
% 
% for q = failed_verifications
%     disp(rad2deg(q));
% end


%% ANIMATE PATHS

%%% Random Linear Path
% path_fig1 = create_robot_figure();
% T1 = forward_kinematics(random_angles(robot), robot);
% T2 = forward_kinematics(random_angles(robot), robot);
% R = line_path(T1(1:3,4,6), T2(1:3,4,6), 200);
% Q = path2angles(R, robot);
% %disp(Q);
% %disp(Q(:,1,:));
% animate_path("angles", Q(:,1,:), robot);

%%% Random Sequence of Linear Paths 
% path_fig2 = create_robot_figure();
% num_points = 5;
% T1 = forward_kinematics(random_angles(robot), robot);
% for i = 1:num_points
%     T2 = forward_kinematics(random_angles(robot), robot);
%     R = line_path(T1(1:3,4,6), T2(1:3,4,6), 200);
%     Q = path2angles(R, robot);
%     animate_path("angles", Q(:,1,:), robot);
%     T1 = T2;
%     pause(0.5);
% end

%%% Linear Path Boomerang
% path_fig3 = create_robot_figure();
% q1 = deg2rad([
%     -70;
%     70;
%     -100;
% ]);
% q2 = deg2rad([
%     45;
%     30;
%     -60;
% ]);
% T1 = forward_kinematics(q1, robot);
% T2 = forward_kinematics(q2, robot);
% R1 = line_path(T1(1:3,4,6), T2(1:3,4,6), 200);
% Q1 = path2angles(R1, robot);
% R2 = line_path(T2(1:3,4,6), T1(1:3,4,6), 200);
% Q2 = path2angles(R2, robot);
% plot_robot(T1);
% pause(1);
% animate_path("angles", Q1(:,1,:), robot);
% pause(0.5);
% animate_path("angles", Q2(:,1,:), robot);


%% Time Parameterization 

%%% Set Linear Path
% param_fig1 = create_robot_figure();
% % q1 = deg2rad([
% %     -70;
% %     70;
% %     -100;
% % ]);
% q1 = deg2rad([
%     0;
%     0;
%     0;
% ]);
% q2 = deg2rad([
%     45;
%     30;
%     -60;
% ]);
% disp(q1);
% T1 = forward_kinematics(q1, robot);
% T2 = forward_kinematics(q2, robot);
% R1 = line_path(T1(1:3,4,6), T2(1:3,4,6), 200);
% Q1 = path2angles(R1, robot);
% dt = min_path_time_func(Q1(:,1,:), robot);
% valid_dt = verify_time_func(Q1(:,1,:), dt, robot);
% 
% %disp(Q1(:,1,:));
% %disp(dt);
% %disp(valid_dt);
% %plot_robot(T1);
% animate_path("angles", Q1(:,1,:), robot, dt);

%%% Random Linear Path
% param_fig2 = create_robot_figure();
% T1 = forward_kinematics(random_angles(robot), robot);
% T2 = forward_kinematics(random_angles(robot), robot);
% R = line_path(T1(1:3,4,6), T2(1:3,4,6), 200);
% Q = path2angles(R, robot);
% dt = min_path_time_func(Q(:,1,:), robot);
% valid_dt = verify_time_func(Q(:,1,:), dt, robot);
% disp(valid_dt);
% if(~valid_dt)
%    disp(dt);
% end
% animate_path("angles", Q(:,1,:), robot, dt);


%% Data Analytics 

%%% Single Test
data_dir_path = "../software/arm_ros2_ws/data/trajectory_tests/";

test_i = 2;

[planned_data, planned_time_param, executed_data, executed_timestamps] = get_trajectory_data(data_dir_path, test_i);

planned_fig = create_robot_figure();
planned_timestamps = param2stamps(planned_time_param);
plot_trajectory(planned_data, planned_timestamps, robot);

executed_fig = create_robot_figure();
plot_trajectory(executed_data, executed_timestamps, robot);

planned_data_cart = angles2path(planned_data, robot);
executed_data_cart = angles2path(executed_data, robot);

planned_param_joint = arc_length_parameterization(planned_data);
executed_param_joint = arc_length_parameterization(executed_data);

planned_param_cart = arc_length_parameterization(planned_data_cart);
executed_param_cart = arc_length_parameterization(executed_data_cart);

angular_vec_errors = vector_errors_alp(executed_data, executed_param_joint, planned_data, planned_param_joint);
cartesian_vec_errors = vector_errors_alp(executed_data_cart, executed_param_cart, planned_data_cart, planned_param_cart);

angular_norm_errors = norm_errors_alp(executed_data, executed_param_joint, planned_data, planned_param_joint);
cartesian_norm_errors = norm_errors_alp(executed_data_cart, executed_param_cart, planned_data_cart, planned_param_cart);

%disp(rad2deg(angular_vec_errors));
%disp(cartesian_norm_errors);

disp("MEAN:");
disp(rad2deg(row_MEAN(angular_vec_errors)));
disp(row_MEAN(cartesian_norm_errors));

disp("MAE:");
disp(rad2deg(row_MAE(angular_vec_errors)));
disp(row_MAE(cartesian_norm_errors));

%disp(rad2deg(row_STD(angular_vec_errors)));
%disp(row_STD(cartesian_norm_errors));

%disp(rad2deg(row_MIN(angular_vec_errors)));
%disp(row_MIN(cartesian_norm_errors));

%disp(rad2deg(row_MAX(angular_vec_errors)));
%disp(row_MAX(cartesian_norm_errors));

disp("95PCT:");
disp(rad2deg(row_PERCENTILE(abs(angular_vec_errors), 95)));
disp(row_PERCENTILE(abs(cartesian_norm_errors), 95));

%disp(rad2deg(row_IQR(angular_vec_errors)));
%disp(row_IQR(cartesian_norm_errors));

%%% Cumulative Stats
% data_dir_path = "../software/arm_ros2_ws/data/trajectory_tests/";
% 
% starting_test = 1;
% 
% metadata = jsondecode(fileread(data_dir_path + "metadata.json"));
% num_tests = metadata.logged_tests;
% 
% all_joint_mean = zeros(3, num_tests);
% all_joint_mae = zeros(3, num_tests);
% all_joint_95pct = zeros(3, num_tests);
% 
% all_cart_mae = zeros(1, num_tests);
% all_cart_95pct = zeros(1, num_tests);
% 
% for test_i = starting_test : num_tests
% 
%     [planned_data, planned_time_param, executed_data, executed_timestamps] = get_trajectory_data(data_dir_path, test_i);
% 
%     planned_data_cart = angles2path(planned_data, robot);
%     executed_data_cart = angles2path(executed_data, robot);
% 
%     planned_param_joint = arc_length_parameterization(planned_data);
%     executed_param_joint = arc_length_parameterization(executed_data);
% 
%     planned_param_cart = arc_length_parameterization(planned_data_cart);
%     executed_param_cart = arc_length_parameterization(executed_data_cart);
% 
%     angular_vec_errors = vector_errors_alp(executed_data, executed_param_joint, planned_data, planned_param_joint);
%     cartesian_vec_errors = vector_errors_alp(executed_data_cart, executed_param_cart, planned_data_cart, planned_param_cart);
% 
%     angular_norm_errors = norm_errors_alp(executed_data, executed_param_joint, planned_data, planned_param_joint);
%     cartesian_norm_errors = norm_errors_alp(executed_data_cart, executed_param_cart, planned_data_cart, planned_param_cart);
% 
% 
%     joint_mean = rad2deg(row_MEAN(angular_vec_errors));
%     joint_mae = rad2deg(row_MAE(angular_vec_errors));
%     joint_95pct = rad2deg(row_PERCENTILE(abs(angular_vec_errors), 95));
% 
%     cart_mae = row_MAE(cartesian_norm_errors);
%     cart_95pct = row_PERCENTILE(abs(cartesian_norm_errors), 95);
% 
%     all_joint_mean(:, test_i) = joint_mean(:);
%     all_joint_mae(:, test_i) = joint_mae(:);
%     all_joint_95pct(:, test_i) = joint_95pct(:);
%     all_cart_mae(:, test_i) = cart_mae(:);
%     all_cart_95pct(:, test_i) = cart_95pct(:);
% end
% 
% %disp("Avg. MEAN: ")
% %disp(mean(all_joint_mean, 2));
% 
% disp("Avg. MAE Angles: ")
% disp(mean(all_joint_mae, 2));
% 
% %disp("Max MAE: ");
% %disp(max(all_joint_mae, [],  2));
% 
% disp("Avg. 95% Angles: ")
% disp(mean(all_joint_95pct, 2));
% 
% %disp("Max 95%: ");
% %disp(max(all_joint_95pct, [], 2));
% 
% disp("Avg. MAE Cartesian: ")
% disp(mean(all_cart_mae, 2));
% 
% disp("Avg. 95% Cartesian: ")
% disp(mean(all_cart_95pct, 2));