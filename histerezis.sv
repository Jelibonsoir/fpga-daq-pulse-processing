module histerezis (input clk, input rst, input [9:0] a,
    input [9:0] ust_esik,
    input [9:0] alt_esik,
    output reg c
);

    always @(posedge clk) begin
        if (rst) begin
            c <= 1'b0;
        end else begin
            if (c == 1'b0) begin
                if (a >= ust_esik) begin
                    c <= 1'b1;
                end
            end
            else begin 
                if (a<=alt_esik) begin
                    c <= 1'b0;
                end
            end
        end
    end
endmodule

