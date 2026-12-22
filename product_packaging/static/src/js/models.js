odoo.define('product_packaging.models', function (require) {
"use strict";

const { PosGlobalState , Orderline, Product , Order } = require('point_of_sale.models');
const Registries = require('point_of_sale.Registries');
const rpc = require('web.rpc');

const PosProductPackagingPosGlobalState = (PosGlobalState) => class PosProductPackagingPosGlobalState extends PosGlobalState {
    async _processData(loadedData) {
        await super._processData(...arguments);
        this.product_packagings = loadedData['product.packaging'] || [];
        this.product_pricelist_items = loadedData['product.pricelist.item'] || [];
        this.product_pricelists = loadedData['product.pricelist'] || [];
        this.product_template = loadedData['product.template'] || [];
        this.product_multi_barcode = loadedData['product.multi.barcode'] || [];
        this.db.add_packagings_multi_barcode(loadedData['product.multi.barcode']);

        //extension para extraer de forma la lista de precios 
        await this._fetchPriceList_Company();
        await this._fetchProductPrices_Listsprice();

    }

    async _fetchPriceList_Company() {
        try {
            // Llamada RPC para obtener la lista de precios por defecto
            const pricelistId = await rpc.query({
                model: 'pos.config',
                method: 'search_read',
                domain: [['id', '=', this.env.pos.config.id]],
                fields: ['pos_pricelist_id'],
            })

            // Guardar el resultado en `Price_list_global` en el estado global
            this.Pricelist_Global = pricelistId;
        } catch (error) {
            console.error("Error al cargar los datos:", error);
        }
    }
    async _fetchProductPrices_Listsprice() {
        try {
            // Llamada RPC para obtener los precios de los productos
            const result = await rpc.query({
                model: 'product.pricelist.item',
                method: 'search_read',
                domain: [["company_id", "=", this.company.id],], // Dominio compañia actual, probar el cambio de compañia
                fields: ['sale_price', 'product_packaging_id', 'product_tmpl_id', 'pricelist_id','product_product_id'],
            });
            // Aplicar redondeo a los precios
            /** 
            result.forEach(item => {
                let price = item.sale_price;
                if (this.config.rounding_normal) {
                    price = Math.round(price);
                }
                if (this.config.rounding_up) {
                    price = this.redondearHaciaArriba(price);
                }
                item.sale_price = price;
            });

            */

            // Guardar el resultado en `Product_Prices` en el estado global
            this.Product_Prices_Listsprices = result;
            } catch (error) {
            console.error("Error al cargar los precios de los productos de la lista de precios:", error);
            }
    }

    redondearHaciaArriba(numero) {
        return (numero % 1 === 0) ? numero : parseInt(numero) + 1;
    }

};
Registries.Model.extend(PosGlobalState, PosProductPackagingPosGlobalState);

const PosProductPackagingOrderline = (Orderline) => class PosProductPackagingOrderline extends Orderline {

    constructor() {
        super(...arguments);
        this.packaging_id = this.packaging_id || false;
        this.pricelist_id = this.pricelist_id || false;
        this.product_packaging_qty = this.product_packaging_qty || 0;
        this.packaging_qty = this.packaging_qty || 0;
        this.packaging_qty_barcode = 1;
        this.packaging_price = this.packaging_price || 0;
        this.is_packaging = this.is_packaging || false;
        this.packaging_note = this.packaging_note || false;
        //nombre del paquete 
        this.packaging_name = this.packaging_name || false;
        this.product_packaging_id = this.product_packaging_id || false;
        this.is_qty_barcode = this.is_qty_barcode || false;
    }

//    clone(){
//        const orderline = super.clone(...arguments);
//        orderline.packaging_qty = this.packaging_qty;
//        return orderline;
//    }

    export_as_JSON(){
        const json = super.export_as_JSON(...arguments);
        json.packaging_id = this.packaging_id;
        json.pricelist_id = this.pricelist_id;
        json.product_packaging_qty = this.product_packaging_qty;
        json.packaging_qty = this.packaging_qty;
        json.packaging_qty_barcode = this.packaging_qty_barcode;
        json.packaging_price = this.packaging_price;
        json.is_packaging = this.is_packaging;
        json.packaging_note = this.packaging_note;
        //nombre del paquete 
        json.packaging_name = this.packaging_name;
        json.product_packaging_id = this.product_packaging_id;
        json.is_qty_barcode = this.is_qty_barcode;
        return json;
    }

    init_from_JSON(json){
        super.init_from_JSON(...arguments);
        this.packaging_id = json.packaging_id;
        this.pricelist_id = json.pricelist_id;
        this.product_packaging_qty = json.product_packaging_qty;
        this.packaging_qty = json.packaging_qty;
        this.packaging_qty_barcode = 1;
        this.packaging_price = json.packaging_price;
        this.is_packaging = json.is_packaging;
        this.packaging_note = json.packaging_note;
         //nombre del paquete
         this.packaging_name = json.packaging_name;
        this.product_packaging_id = json.product_packaging_id;
        this.is_qty_barcode = json.is_qty_barcode;
    }

    export_for_printing() {
        return {
            ...super.export_for_printing(...arguments),
            product_packaging_qty: this.product_packaging_qty,
            packaging_qty: this.packaging_qty,
            packaging_price: this.packaging_price,
            is_packaging: this.is_packaging,
            packaging_note: this.packaging_note,
            packaging_name: this.packaging_name,
        };
    }

//    get_packaging_qty(){
//        return this.packaging_qty;
//    }
//
//    set_packaging_qty(packaging_qty){
//        this.packaging_qty = packaging_qty;
//    }

    set_quantity(quantity, keep_price, is_numpad) {
        let adjusted_quantity;
        if (this.is_packaging && this.product_packaging_qty >= 1) {
//            this.packaging_qty_barcode = this.packaging_qty_barcode + 1
//            if ( is_numpad === false ) {
//                if (this.is_qty_barcode){
//                    adjusted_quantity = this.packaging_qty_barcode * this.product_packaging_qty
//                }else {
//                    adjusted_quantity = quantity * this.product_packaging_qty
//                }
//            } else {
//                adjusted_quantity = quantity * this.product_packaging_qty
//            }
            if (is_numpad){
                adjusted_quantity = quantity * this.product_packaging_qty
            } else {
                this.packaging_qty_barcode = this.packaging_qty_barcode + 1
                if (this.is_qty_barcode){
                    adjusted_quantity = this.packaging_qty_barcode * this.product_packaging_qty
                }else {
                    adjusted_quantity = quantity * this.product_packaging_qty
                }
            }

            if (quantity) {
//                if ( is_numpad === false ) {
//                    if (this.is_qty_barcode){
//                        this.packaging_qty = this.packaging_qty_barcode
//                    }
//                    else {
//                        this.packaging_qty = quantity
//                    }
//                } else {
//                    this.packaging_qty = quantity
//                }
                if (is_numpad){
                    this.packaging_qty = quantity
                } else {
                    if (this.is_qty_barcode){
                        this.packaging_qty = this.packaging_qty_barcode
                    }
                    else {
                        this.packaging_qty = quantity
                    }
                }

            }
            if (quantity <= 0) {
                this.order.remove_orderline(this);
                return;
            }
            return super.set_quantity(adjusted_quantity, keep_price, is_numpad);
        } else {
            return super.set_quantity(...arguments);
        }
    }

    set_unit_price(price) {
        if (this.is_packaging && this.product_packaging_qty > 1) {
            const adjusted_price = price / this.product_packaging_qty;
            console.log('adjusted_price def', adjusted_price)
            return super.set_unit_price(adjusted_price);
        } else {
            return super.set_unit_price(price);
        }
    }

    
}

Registries.Model.extend(Orderline, PosProductPackagingOrderline);

const PosProductPackagingProduct = (Product) => class PosProductPackagingProduct extends Product {
    get_price(pricelist, quantity, price_extra) {
        var self = this;
        var date = moment();

        if (!pricelist) {
            alert(_t(
                'An error occurred when loading product prices. ' +
                'Make sure all pricelists are available in the POS.'
            ));
        }

        var pricelist_items = _.filter(
            self.applicablePricelistItems[pricelist.id],
            function (item) {
                return self.isPricelistItemUsable(item, date);
            }
        );

        var price = self.lst_price;
        if (price_extra){
            price += price_extra;
        }
        _.find(pricelist_items, function (rule) {
            if (rule.min_quantity && quantity < rule.min_quantity) {
                return false;
            }
            if (rule.base === 'pricelist') {
                let base_pricelist = _.find(self.pos.pricelists, function (pricelist) {
                    return pricelist.id === rule.base_pricelist_id[0];
                });
                if (base_pricelist) {
                    price = self.get_price(base_pricelist, quantity);
                }
            } else if (rule.base === 'standard_price') {
                price = self.standard_price;
            }
            if (rule.compute_price === 'margin' && rule.applied_on === '1_product') {
                price = rule.sale_price;
                return true;
            }
            if (rule.compute_price === 'fixed') {
                price = rule.fixed_price;
                return true;
            } else if (rule.compute_price === 'percentage') {
                price = price - (price * (rule.percent_price / 100));
                return true;
            } else {
                var price_limit = price;
                price = price - (price * (rule.price_discount / 100));
                if (rule.price_round) {
                    price = round_pr(price, rule.price_round);
                }
                if (rule.price_surcharge) {
                    price += rule.price_surcharge;
                }
                if (rule.price_min_margin) {
                    price = Math.max(price, price_limit + rule.price_min_margin);
                }
                if (rule.price_max_margin) {
                    price = Math.min(price, price_limit + rule.price_max_margin);
                }
                return true;
            }

//            if (rule.compute_price === 'margin') {
//                price = rule.sale_price;
//                return true;
//            }
            return false;
        });
//        // Modificar aquí para usar `sale_price` si `price` no está definido
//        if (price === undefined || price === null) {
//            var pricelist_item = _.find(self.applicablePricelistItems[pricelist.id], function (item) {
//                return item.product_id[0] === self.id;
//            });
//            if (pricelist_item && pricelist_item.sale_price) {
//                price = pricelist_item.sale_price;
//            }
//        }

        //en caso esten activas las opciones de redondeo se redondea el precio
        if(this.pos.config.rounding_normal){
            price = Math.round(price);
        }

        if(this.pos.config.rounding_up){
            price = this.redondearHaciaArriba(price);
        }
        
        return price;
    }

    redondearHaciaArriba(numero) {
        return (numero % 1 === 0) ? numero : parseInt(numero) + 1;
    }

    get_display_price(pricelist, quantity, price_extra) {
        return this.get_price(pricelist, quantity, price_extra);
    }
}

Registries.Model.extend(Product, PosProductPackagingProduct);

const PosProductPackagingOrder = (Order) => class PosProductPackagingOrder extends Order {
    add_product(product, options){
        if(this.pos.doNotAllowRefundAndSales() &&
        this._isRefundAndSaleOrder() &&
        (!options.quantity || options.quantity > 0)) {
            Gui.showPopup('ErrorPopup', {
                title: _t('Refund and Sales not allowed'),
                body: _t('It is not allowed to mix refunds and sales')
            });
            return;
        }
        if(this._printed){
            // when adding product with a barcode while being in receipt screen
            this.pos.removeOrder(this);
            return this.pos.add_new_order().add_product(product, options);
        }
        this.assert_editable();
        options = options || {};
        var line = Orderline.create({}, {pos: this.pos, order: this, product: product});
        this.fix_tax_included_price(line);

        this.set_orderline_options(line, options);
        /// se cancelara la opcion de fusionar lineas, cada que se selecciones se insertara una nueva linea en la orden
        /**         
        var to_merge_orderline;
        for (var i = 0; i < this.orderlines.length; i++) {
            let existing_line = this.orderlines.at(i);
            if(existing_line.packaging_note === line.packaging_note && existing_line.product.id === line.product.id && options.merge !== false){
                to_merge_orderline = this.orderlines.at(i);
            }
        }
        if (to_merge_orderline){
            to_merge_orderline.merge(line);
            this.select_orderline(to_merge_orderline);
        } else {
            this.add_orderline(line);
            this.select_orderline(this.get_last_orderline());
        }

        */
       
        this.add_orderline(line);
        this.select_orderline(this.get_last_orderline());

        if (options.draftPackLotLines) {
            this.selected_orderline.setPackLotLines({ ...options.draftPackLotLines, setQuantity: options.quantity === undefined });
        }
    }
}
Registries.Model.extend(Order, PosProductPackagingOrder);

});
