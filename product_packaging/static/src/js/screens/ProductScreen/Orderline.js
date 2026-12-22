odoo.define('product_packaging.Orderline', function(require) {
    'use strict';

    const Orderline = require('point_of_sale.Orderline');
    const Registries = require('point_of_sale.Registries');

    const OrderlineCustom = Orderline => class extends Orderline {
            constructor(obj, options) {
                super(...arguments);
                this.packaging_qty = options.packaging_qty || 1;
                this.is_packaging = options.is_packaging || false
            }
            export_as_JSON() {
                const json = super.export_as_JSON();
                json.packaging_qty = this.packaging_qty;
                json.is_packaging = this.is_packaging;
                return json;
            }
            init_from_JSON(json) {
                super.init_from_JSON(json);
                this.packaging_qty = json.packaging_qty || 1;
                this.is_packaging = json.is_packaging || false;
            }
            set_quantity(quantity, keep_price){
                if (this.is_packaging && this.packaging_qty >= 1) {
                    const adjusted_quantity = quantity * this.packaging_qty;
                    super.set_quantity(adjusted_quantity, keep_price);
                } else {
                    super.set_quantity(quantity, keep_price);
                }
            }
            set_unit_price(price){
                if (this.is_packaging && this.packaging_qty > 1) {
                    let adjusted_price = price * this.packaging_qty;
                    
                    if (this.env.pos.config.rounding_normal) {
                        adjusted_price = Math.round(adjusted_price);
                      }
                      
                      if (this.env.pos.config.rounding_up) {
                        adjusted_price = this.redondearHaciaArriba(adjusted_price);
                      }
                    super.set_unit_price(adjusted_price);
                } else {
                    super.set_unit_price(price);
                }
            }

            redondearHaciaArriba(numero) {
                return (numero % 1 === 0) ? numero : parseInt(numero) + 1;
              }

            clone(){
                const orderline = super.clone(...arguments);
                orderline.packaging_qty = this.packaging_qty;
                orderline.is_packaging = this.is_packaging;
                return orderline;
            }
        };

    Registries.Component.extend(Orderline, OrderlineCustom);

    return Orderline;
});