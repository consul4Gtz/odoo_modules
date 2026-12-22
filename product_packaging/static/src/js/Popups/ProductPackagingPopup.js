odoo.define("product_packaging.ProductPackagingPopup", function (require) {
  "use strict";

  const { useService } = require("@web/core/utils/hooks");
  const AbstractAwaitablePopup = require("point_of_sale.AbstractAwaitablePopup");
  const Registries = require("point_of_sale.Registries");
  const { _lt } = require("web.core");

  class ProductPackagingPopup extends AbstractAwaitablePopup {
    setup() {
      super.setup();
      //this.rpc = useService("rpc");
      this.product = this.env.pos.db.get_product_by_id(this.props.product_id);
      this.selectedPricelistId = null;
      this.packagings = this.env.pos.product_packagings.filter((packaging) => {
        return packaging.product_id[0] === this.props.product_id;
      });
      this.filteredPackagings = this.packagings.map((packaging) => ({
        ...packaging,
        price: "N/A",
        isSelectable: false,
      }));
      this.loadDefaultPricelist();
      this.price_product = this.props.price_product;
    }
    async loadDefaultPricelist() {
      try {
        //
        //
        /**  
                const pricelistId = await this.rpc({
                    model: 'pos.config',
                    method: 'search_read',
                    domain: [['id', '=', this.env.pos.config.id]],
                    fields: ['pos_pricelist_id'],
                })
                */

        //llamado Global
        const pricelistId = this.env.pos.Pricelist_Global;
        //console.log("Lista de precios en global", pricelistIdRCP[0].pos_pricelist_id[0] )
        //
        if (pricelistId) {
          this.selectedPricelistId = pricelistId[0].pos_pricelist_id[0];
          await this.loadPackagingsWithPricelist();
        } else {
          //                    console.warn('No se encontró una lista de precios por defecto.');
          this.filteredPackagings = this.packagings.map((packaging) => ({
            ...packaging,
            price: "N/A",
            isSelectable: false,
          }));
        }
      } catch (error) {
        console.error(
          "Error al obtener la lista de precios por defecto:",
          error
        );
      }
    }
    async loadPackagingsWithPricelist() {
      
      try {

        //se comentara la llamada rpc para obtener los precios de los paquetes
        
        /*const result = await this.rpc({
          model: "product.pricelist.item",
          method: "search_read",
          domain: [
            ["pricelist_id", "=", this.selectedPricelistId],
            [
              "product_product_id",
              "in",
              this.packagings.map((p) => p.product_id[0]),
            ],
          ],
          fields: ["sale_price", "product_packaging_id", "product_tmpl_id"],
        }); */

        //recibir del global la consulta de precios por lista de precios

        // console.log("result de paquetes sin Rcp filtrados copi", filteredPrices);
        //filtro donde busca la lista de precios por defecto, ademas toma solo los paquetes correspondientes a la lista de precios
        const result = this.env.pos.Product_Prices_Listsprices.filter(item => {
            return (
                item.pricelist_id[0] === this.selectedPricelistId &&
                this.packagings.map((p) => p.product_id[0]).includes(item.product_product_id[0])
            );
        });

        /*
        const productTemplatePrices = await this.rpc({
          model: "product.template",
          method: "search_read",
          domain: [["id", "in", this.packagings.map((p) => p.product_id[0])]],
          fields: ["list_price"],
        });

       

        const productPriceMap = {};
        productTemplatePrices.forEach((product) => {
          productPriceMap[product.id] = product.list_price;
        });
        */

        this.filteredPackagings = this.packagings.map((packaging) => {
          let pricelistItem = result.find(
            (item) => item.product_packaging_id[0] === packaging.id
          );
          //console.log("pricelistItem rcp", pricelistItem);
          

          if (!pricelistItem) {
            //pricelistItem = result.find(item => item.product_tmpl_id[0] === packaging.product_id[0]);
          }
          let formattedPrice = pricelistItem
            ? (pricelistItem.sale_price.toFixed(2) * packaging.qty).toFixed(2)
            : 0 * packaging.qty;

          
            if (this.env.pos.config.rounding_normal) {
              formattedPrice = Math.round(formattedPrice);
            }
            
            if (this.env.pos.config.rounding_up) {
              formattedPrice = this.redondearHaciaArriba(formattedPrice);
            }

          
          return {
            ...packaging,
            price: formattedPrice,
            isSelectable: formattedPrice !== 0 * packaging.qty, // Sólo será seleccionable si el precio es diferente de 0
          };
        });


        this.render();
      } catch (error) {
        console.error(
          "Error al obtener la lista de precios por defecto o cargar los precios de lista de precios :",
          error
        );
      }
    }

    redondearHaciaArriba(numero) {
      return (numero % 1 === 0) ? numero : parseInt(numero) + 1;
    }
    async updatePrices(event) {
      this.selectedPricelistId = parseInt(event.target.value, 10);
      //no se usara rpc para obtener los precios de los paquetes
        /** 
      const result = await this.rpc({
        model: "product.pricelist.item",
        method: "search_read",
        domain: [
          ["pricelist_id", "=", this.selectedPricelistId],
          [
            "product_product_id",
            "in",
            this.packagings.map((p) => p.product_id[0]),
          ],
        ],
        fields: ["sale_price", "product_packaging_id", "product_tmpl_id"],
      });

      */
        //para obtener los precios de los paquetes se obtendra de la lista de precios global
      const result = this.env.pos.Product_Prices_Listsprices.filter(item => {
        return (
            item.pricelist_id[0] === this.selectedPricelistId &&
            this.packagings.map((p) => p.product_id[0]).includes(item.product_product_id[0])
        );
      });


      //penndiente de cambio
      /** 
      const productTemplatePrices = await this.rpc({
        model: "product.template",
        method: "search_read",
        domain: [["id", "in", this.packagings.map((p) => p.product_id[0])]],
        fields: ["list_price"],
      });
      const productPriceMap = {};
      productTemplatePrices.forEach((product) => {
        productPriceMap[product.id] = product.list_price;
      });
      */

      this.filteredPackagings = this.packagings.map((packaging) => {
        let pricelistItem = result.find(
          (item) => item.product_packaging_id[0] === packaging.id
        );

        if (!pricelistItem) {
          //pricelistItem = result.find(item => item.product_tmpl_id[0] === packaging.product_id[0]);
        }
        const formattedPrice = pricelistItem
          ? (pricelistItem.sale_price.toFixed(2) * packaging.qty).toFixed(2)
          : 0 * packaging.qty;

          if (this.env.pos.config.rounding_normal) {
            formattedPrice = Math.round(formattedPrice);
          }
          
          if (this.env.pos.config.rounding_up) {
            formattedPrice = this.redondearHaciaArriba(formattedPrice);
          }
        
        
        return {
          ...packaging,
          price: formattedPrice,
          isSelectable: formattedPrice !== 0 * packaging.qty, // Sólo será seleccionable si el precio es diferente de 0
        };
      });
      this.render();
    }

    async selectProduct() {
      const order = this.env.pos.get_order();
      if (this.product && order) {
        order.add_product(this.product, {
          price: this.price_product,
          quantity: 1,
          extras: {
            packaging_qty: 1,
            price_manually_set: true,
          },
        });
      }
      this.cancel();
    }
    async selectPackaging(event) {
      const packagingId = parseInt(event.currentTarget.dataset.packagingId, 10);
      const selectedPackaging = this.filteredPackagings.find(
        (packaging) => packaging.id === packagingId
      );
      // Solo permite la selección si el empaque tiene un precio y es seleccionable
      if (selectedPackaging && selectedPackaging.isSelectable) {
        const product = this.env.pos.db.get_product_by_id(
          this.props.product_id
        );
        if (product) {
          const order = this.env.pos.get_order();
          order.add_product(product, {
            price: selectedPackaging.price / selectedPackaging.qty,
            quantity: selectedPackaging.qty,
            //                        packaging_qty: selectedPackaging.qty,
            extras: {
              packaging_id: selectedPackaging.id,
              pricelist_id: this.selectedPricelistId,
              product_packaging_qty: selectedPackaging.qty,
              is_packaging: true,
              packaging_note:
                selectedPackaging.name +
                " de " +
                selectedPackaging.qty +
                " " +
                selectedPackaging.product_uom_id[1] +
                " por " +
                selectedPackaging.price,
              price_manually_set: true,
              packaging_qty: 1,
              product_packaging_id: selectedPackaging.id,
              packaging_price: selectedPackaging.price,
              //nombre del paquete
              packaging_name: selectedPackaging.name,
              is_qty_barcode: true,
            },
          });
        }
        this.cancel();
      }
    }
  }

  ProductPackagingPopup.template = "product_packaging.ProductPackagingPopup";
  ProductPackagingPopup.defaultProps = {
    cancelText: _lt("Cancel"),
    title: _lt("Agregar paquete Producto"),
  };
  Registries.Component.add(ProductPackagingPopup);
  return ProductPackagingPopup;
});
