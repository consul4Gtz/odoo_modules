odoo.define('product_packaging.db', function (require) {
    'use strict';

    var utils = require('web.utils');
    const PosDB = require('point_of_sale.DB');
//    const { useService } = require("@web/core/utils/hooks");

    PosDB.include({
        init: function(options){
            this._super(options);
            this.product_packaging_by_multi_barcode = {}
        },

        _product_search_string: function(product){
            var str = product.display_name;

            if (product.barcode) {
                str += '|' + product.barcode;
            }
            if (product.default_code) {
                str += '|' + product.default_code;
            }
            if (product.description) {
                str += '|' + product.description;
            }
            if (product.description_sale) {
                str += '|' + product.description_sale;
            }
            if (product.barcode_list) {
                str += '|' + product.barcode_list;
//                const barcodes = await this.rpc({
//                    model: 'product.multi.barcode',
//                    method: 'read',
//                    args: [product.product_multi_barcode_ids, ['name']], // Obtener solo el campo 'name'
//                });
//                const barcodeNames = barcodes.map(barcode => barcode.name);
//                const barcodeStr = barcodeNames.join(', ');
                // str += '|' + product.description_sale;  // This line is commented out
            }
            str  = product.id + ':' + str.replace(/[\n:]/g,'') + '\n';
            return str;
        },
        add_products: function(products){
            var stored_categories = this.product_by_category_id;

            if(!(products instanceof Array)){
                products = [products];
            }
            for(var i = 0, len = products.length; i < len; i++){
                var product = products[i];
                if (product.id in this.product_by_id) continue;
                if (product.available_in_pos){
                    var search_string = utils.unaccent(this._product_search_string(product));
                    var categ_id = product.pos_categ_id ? product.pos_categ_id[0] : this.root_category_id;
                    product.product_tmpl_id = product.product_tmpl_id[0];
                    if(!stored_categories[categ_id]){
                        stored_categories[categ_id] = [];
                    }
                    stored_categories[categ_id].push(product.id);

                    if(this.category_search_string[categ_id] === undefined){
                        this.category_search_string[categ_id] = '';
                    }
                    this.category_search_string[categ_id] += search_string;

                    var ancestors = this.get_category_ancestors_ids(categ_id) || [];

                    for(var j = 0, jlen = ancestors.length; j < jlen; j++){
                        var ancestor = ancestors[j];
                        if(! stored_categories[ancestor]){
                            stored_categories[ancestor] = [];
                        }
                        stored_categories[ancestor].push(product.id);

                        if( this.category_search_string[ancestor] === undefined){
                            this.category_search_string[ancestor] = '';
                        }
                        this.category_search_string[ancestor] += search_string;
                    }
                }
                this.product_by_id[product.id] = product;
                if(product.barcode && product.active){
                    this.product_by_barcode[product.barcode] = product;
                }
            }
        },
        add_packagings: function(productPackagings){
            productPackagings.forEach(productPackaging => {
                if (productPackaging) {
                    this.product_packaging_by_barcode[productPackaging.id] = productPackaging;
                }
            });
        },
        add_packagings_multi_barcode: function(packagingsMultiBarcode){
            packagingsMultiBarcode.forEach(packagingMultiBarcode => {
                if (packagingMultiBarcode) {
                    this.product_packaging_by_multi_barcode[packagingMultiBarcode.name] = packagingMultiBarcode;
                }
            });
        },
        get_product_by_barcode: function(barcode){
            if(this.product_by_barcode[barcode]){
                return this.product_by_barcode[barcode];
            // } else if (this.product_packaging_by_barcode[barcode]) {
            //     return this.product_by_id[this.product_packaging_by_barcode[barcode].product_id[0]];
            } else if (this.product_packaging_by_multi_barcode[barcode]) {
                return this.product_by_id[this.product_packaging_by_multi_barcode[barcode].product_prod_id[0]]
            }
            return undefined;
        },
    });
});