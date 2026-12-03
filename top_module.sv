module top_module (
    input clk,
    input rst,
    input [9:0] signal_in,
    input [9:0] upper_threshold,
    input [9:0] lower_threshold,
    
    output [19:0] last_energy,
    output last_energy_valid,
    output [31:0] timestamp_out
);

    wire connection;
    wire connection_two;
    wire connection_three;

    
    reg [9:0] d1, d2;
    always @(posedge clk) begin
        if (rst) begin
            d1 <= 10'd0;
            d2 <= 10'd0;
        end else begin
            d1 <= signal_in;
            d2 <=d1;
        end
    end
    
    
    hysterezis u_hysterezis (
        .clk(clk),
        .rst(rst),
        .signal_in(signal_in),
        .upper_threshold(upper_threshold),
        .lower_threshold(lower_threshold),
        .signal_out(connection)
    );

    edge_detector edge_det(
        .clk(clk),
        .rst(rst),
        .signal_in(connection),
        .start_pulse(connection_two),
        .stop_pulse(connection_three)
    );
    
    integrator integrator_int(
        .clk(clk),
        .rst(rst),
        .adc_in(d2),
        .start_pulse(connection_two),
        .stop_pulse(connection_three),
        .energy(last_energy),
        .energy_valid(last_energy_valid)
    );

    timestamp timestamp_o(
        .clk(clk),
        .rst(rst),
        .start_pulse(connection_two),
        .time_stamp(timestamp_out)
    );

endmodule  

