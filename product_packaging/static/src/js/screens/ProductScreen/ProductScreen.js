odoo.define('product_packaging.ProductScreen', function(require) {
    "use strict";

    const ProductScreen = require('point_of_sale.ProductScreen');
    const Registries = require('point_of_sale.Registries');
    const NumberBuffer = require('point_of_sale.NumberBuffer');

    const PosPackagingProductScreen = ProductScreen => class extends ProductScreen {
        async _getAddProductOptions(product, code) {
            let price_extra = 0.0;
            let draftPackLotLines, weight, description, packLotLinesToEdit, packaging_product_id, price_manually_set, product_product_id, price, packaging_note, is_packaging, product_packaging_qty, is_qty_barcode;
            //cargar el precio y el nombre del paquete , por codigo de barras
            let packaging_name, packaging_price, product_packaging_id;

            if (_.some(product.attribute_line_ids, (id) => id in this.env.pos.attributes_by_ptal_id)) {
                let { confirmed, payload } = await this._openProductConfiguratorPopup(product);
                if (confirmed) {
                    description = payload.selected_attributes.join(', ');
                    price_extra += payload.price_extra;
                } else {
                    return;
                }
            }

            // Gather lot information if required.
            if (['serial', 'lot'].includes(product.tracking) && (this.env.pos.picking_type.use_create_lots || this.env.pos.picking_type.use_existing_lots)) {
                const isAllowOnlyOneLot = product.isAllowOnlyOneLot();
                if (isAllowOnlyOneLot) {
                    packLotLinesToEdit = [];
                } else {
                    const orderline = this.currentOrder
                        .get_orderlines()
                        .filter(line => !line.get_discount())
                        .find(line => line.product.id === product.id);
                    if (orderline) {
                        packLotLinesToEdit = orderline.getPackLotLinesToEdit();
                    } else {
                        packLotLinesToEdit = [];
                    }
                }
                // if the lot information exists in the barcode, we don't need to ask it from the user.
                if (code && code.type === 'lot') {
                    // consider the old and new packlot lines
                    const modifiedPackLotLines = Object.fromEntries(
                        packLotLinesToEdit.filter(item => item.id).map(item => [item.id, item.text])
                    );
                    const newPackLotLines = [
                        { lot_name: code.code },
                    ];
                    draftPackLotLines = { modifiedPackLotLines, newPackLotLines };
                } else {
                    const { confirmed, payload } = await this.showPopup('EditListPopup', {
                        title: this.env._t('Lot/Serial Number(s) Required'),
                        isSingleItem: isAllowOnlyOneLot,
                        array: packLotLinesToEdit,
                    });
                    if (confirmed) {
                        // Segregate the old and new packlot lines
                        const modifiedPackLotLines = Object.fromEntries(
                            payload.newArray.filter(item => item.id).map(item => [item.id, item.text])
                        );
                        const newPackLotLines = payload.newArray
                            .filter(item => !item.id)
                            .map(item => ({ lot_name: item.text }));

                        draftPackLotLines = { modifiedPackLotLines, newPackLotLines };
                    } else {
                        // We don't proceed on adding product.
                        return;
                    }
                }
            }

            // Take the weight if necessary.
            if (product.to_weight && this.env.pos.config.iface_electronic_scale) {
                // Show the ScaleScreen to weigh the product.
                if (this.isScaleAvailable) {
                    const { confirmed, payload } = await this.showTempScreen('ScaleScreen', {
                        product,
                    });
                    if (confirmed) {
                        weight = payload.weight;
                    } else {
                        // do not add the product;
                        return;
                    }
                } else {
                    await this._onScaleNotAvailable();
                }
            }

            if (code && this.env.pos.db.product_packaging_by_barcode[code.code]) {
                weight = this.env.pos.db.product_packaging_by_barcode[code.code].qty;
            }
            if (code && this.env.pos.db.product_packaging_by_multi_barcode[code.code]) {
                const packagingData = this.env.pos.db.product_packaging_by_multi_barcode[code.code];
                
                if (packagingData.product_packaging_id) {

                packaging_product_id = this.env.pos.db.product_packaging_by_multi_barcode[code.code].product_packaging_id[0];
                product_product_id = this.env.pos.db.product_packaging_by_multi_barcode[code.code].product_prod_id[0]
                weight = this.env.pos.db.product_packaging_by_barcode[packaging_product_id].qty;

                //sustitucion de llamada rpc por llamada global
                /** 
                const pricelistId = await this.rpc({
                        model: 'pos.config',
                        method: 'search_read',
                        domain: [['id', '=', this.env.pos.config.id]],
                        fields: ['pos_pricelist_id'],
                    })
                    Pricelist_Global
                */
                

                const pricelistId = this.env.pos.Pricelist_Global;

                if (pricelistId && packaging_product_id) {
                    const selectedPricelistId = pricelistId[0].pos_pricelist_id[0];
                    //se comentara la llamada rpc para obtener los precios de los paquetes desde la lista de precios de forma global , se usara el filtrado equivalente
                    /** 
                     * 
                    const result = await this.rpc({
                        model: 'product.pricelist.item',
                        method: 'search_read',
                        domain: [['pricelist_id', '=', selectedPricelistId], ['product_packaging_id', '=', packaging_product_id]],
                        fields: ['sale_price', 'product_packaging_id', 'product_tmpl_id'],
                    });
                     */

                    const result = this.env.pos.Product_Prices_Listsprices.filter(item => {
                        return (
                            item.pricelist_id[0] === selectedPricelistId && item.product_packaging_id[0] === packaging_product_id
                        );
                    });

                    if (result[0]){
                        price = result[0].sale_price
                    }
                    else{
                        price = 1
                    }
                 }
                
                ///redondeo del precio del paquete desde el codigo de barras 

                let price_packaging = price.toFixed(2) * weight

                if (this.env.pos.config.rounding_normal) {
                    price_packaging = Math.round(price_packaging);
                  }
                  
                  if (this.env.pos.config.rounding_up) {
                    price_packaging = this.redondearHaciaArriba(price_packaging);
                  }
                
                  //recalcular price para mas precision 
                price = (price_packaging / weight)
                //id del producto
                product_packaging_id = packaging_product_id || false
                packaging_note = this.env.pos.db.product_packaging_by_barcode[packaging_product_id].name + ' de ' + this.env.pos.db.product_packaging_by_barcode[packaging_product_id].qty + ' ' + this.env.pos.db.product_packaging_by_barcode[packaging_product_id].product_uom_id[1] + ' por ' + price_packaging.toFixed(2)
                is_packaging = true
                is_qty_barcode = true
                //nombre del paquete 
                packaging_name = this.env.pos.db.product_packaging_by_barcode[packaging_product_id].name
                packaging_price = price_packaging.toFixed(2)
                
             }
            }
            return { draftPackLotLines, quantity: weight, description, price_extra , price: price, extras: { product_packaging_qty: weight , is_packaging: is_packaging, packaging_note: packaging_note , product_packaging_id: product_packaging_id, packaging_name: packaging_name, packaging_price: packaging_price, packaging_qty: 1 , price_manually_set: true, is_qty_barcode: is_qty_barcode} };
//            return { draftPackLotLines, quantity: weight, description, price_extra, extras: { product_packaging_qty: weight , is_packaging: is_packaging, packaging_note: packaging_note , packaging_qty: 1 } };
        }

        redondearHaciaArriba(numero) {
            return (numero % 1 === 0) ? numero : parseInt(numero) + 1;
          }
        _setValue(val) {
            if (this.currentOrder.get_selected_orderline()) {
                if (this.env.pos.numpadMode === 'quantity') {
                    const result = this.currentOrder.get_selected_orderline().set_quantity(val, false, true);
                    if (!result) NumberBuffer.reset();
                } else if (this.env.pos.numpadMode === 'discount') {
                    this.currentOrder.get_selected_orderline().set_discount(val);
                } else if (this.env.pos.numpadMode === 'price') {
                    var selected_orderline = this.currentOrder.get_selected_orderline();
                    selected_orderline.price_manually_set = true;
                    selected_orderline.set_unit_price(val);
                }
            }
        }
    }
    Registries.Component.extend(ProductScreen, PosPackagingProductScreen);

    return ProductScreen;
});