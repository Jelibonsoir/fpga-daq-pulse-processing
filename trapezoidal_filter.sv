module trapezoidal_filter(
    input clk,
    input rst,
    input [9:0] adc_in,
    output reg [19:0] shaped_out
);
     reg [9:0] d1, d2, d3, d4;
     reg signed [11:0] diff; 
     reg signed [21:0] acc;

     always @(posedge clk) begin
        if (rst) begin
            d1 <= 0; d2 <= 0; d3 <= 0; d4 <= 0;
            diff <= 0;
            acc <= 0;
            shaped_out <= 0;
        end else begin
            d1 <= adc_in;
            d2 <= d1;
            d3 <= d2;
            d4 <= d3;

            diff <= $signed(adc_in) -$signed(d4);
            acc <= acc + diff;

         if (acc > 0) begin
                shaped_out <= acc[19:0];
            end else begin
                shaped_out <= 20'd0;
            end
        end
    end
endmodule

