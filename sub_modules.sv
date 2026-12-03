module hysterezis (
    input clk,
    input rst,
    input [9:0] signal_in,
    input [9:0] upper_threshold,
    input [9:0] lower_threshold,
    output reg signal_out
);
    always @(posedge clk) begin
        if (rst) begin
            signal_out <= 1'b0;
        end else begin
            if (signal_out == 1'b0) begin
                if (signal_in >= upper_threshold) begin 
                    signal_out <= 1'b1;
                end
            end
            else begin
                if (signal_in <= lower_threshold) begin
                    signal_out <= 1'b0;
                end
            end    
        end
    end
endmodule





module edge_detector (
    input clk,
    input rst,
    input signal_in,
    output reg start_pulse,
    output reg stop_pulse
);

    reg signal_prev;

    always @(posedge clk) begin
        if (rst) begin
            signal_prev <= 1'b0;
            start_pulse <= 1'b0;
            stop_pulse <= 1'b0;
        end else begin
            signal_prev <= signal_in;

            if (signal_in == 1'b1 && signal_prev == 1'b0) begin
                start_pulse <= 1'b1;
            end else begin
                start_pulse <= 1'b0;
            end

            if (signal_in == 1'b0 && signal_prev == 1'b1) begin
                stop_pulse <= 1'b1;
            end else begin
                stop_pulse <= 1'b0;
            end
        end
    end
endmodule
        
module integrator (
    input clk,
    input rst,
    input [9:0] adc_in,
    input start_pulse,
    input stop_pulse,

    output reg [19:0] energy, 
    output reg energy_valid

);

    reg [19:0] acc;
    reg int_act;

    always @(posedge clk) begin
        if (rst) begin
            acc <= 20'd0;
            energy <= 20'd0;
            energy_valid <= 1'b0;
            int_act <= 1'b0;
        end else begin
            energy_valid <= 1'b0;

            if (start_pulse) begin
                acc <= adc_in;
                int_act <= 1'b1;
            end

            else if (stop_pulse && int_act) begin
                energy <= acc;
                energy_valid <= 1'b1;
                int_act <= 1'b0;
                acc <= 20'd0;
            end
            else if (int_act) begin
                acc <= acc + adc_in;
            end
        end
    end
endmodule

module timestamp(
    input clk,
    input rst,
    input start_pulse,
    output reg [31:0] time_stamp
);

    reg [31:0] counter;
    
    always @(posedge clk) begin
        if (rst) begin
            counter <= 32'd0;
            time_stamp <= 32'd0;
        end else begin
            counter <= counter+1;

            if (start_pulse) begin
                time_stamp <=counter;
            end
        end
    end
endmodule
