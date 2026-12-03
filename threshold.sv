/*
Saatsiz örnek:
module threshold (input [9:0] a, input [9:0] b, output c);
assign c = (a>b);
endmodule
*/

/* 
Saatli örnek:
module threshold (input clk, input rst, input [9:0] a, input [9:0] esik, output reg c);
    always @(posedge clk) begin
        if (rst) begin
            c <= 1'b0;
        end else begin
            if (a>=esik) begin
                c <= 1'b1;
            end else begin
                c <= 1'b0;
            end
        end
    end
endmodule
*/

module threshold (input clk, input rst, input [9:0] a, input [9:0] esik, output reg c);
    
    reg [2:0] sayac;
    parameter SURE = 3'd5;
    
    always @(posedge clk) begin
        if (rst) begin
            c <= 1'b0;
            sayac <= 3'd0;
        end else begin
            if (a >= esik) begin
                if (sayac < SURE) begin 
                    sayac <= sayac + 1;
                end else begin
                    c <= 1'b1;
                end
            end else begin
                sayac <= 3'd0;
                c <= 1'b0;
            end
        end
    end
endmodule


