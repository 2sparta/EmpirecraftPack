// priority: -300
// Базовые письменные принадлежности остаются доступными после проходов прогрессии.
// Рецепт справочника работает и когда его опциональный датапак выключен.
// 1.21.1: forge:* -> c:*, tfc:damage_inputs_shapeless_crafting -> tfc:advanced_shapeless_crafting,
// nbt -> components.
ServerEvents.recipes(event => {
  const recipes = {
    'minecraft:paper': {
      type: 'minecraft:crafting_shaped', pattern: ['SSS'],
      key: {S: {item: 'minecraft:sugar_cane'}},
      result: {id: 'minecraft:paper', count: 3}
    },
    'minecraft:book': {
      type: 'minecraft:crafting_shapeless',
      ingredients: [{item: 'minecraft:paper'}, {item: 'minecraft:paper'},
        {item: 'minecraft:paper'}, {item: 'minecraft:leather'}],
      result: {id: 'minecraft:book', count: 1}
    },
    'empirecraft_guidebook:handbook': {
      type: 'minecraft:crafting_shapeless', ingredients: [{item: 'minecraft:paper'}],
      result: {id: 'patchouli:guide_book', count: 1,
        components: {'patchouli:book': 'empirecraft_guidebook:handbook'}}
    }
  }
  Object.keys(recipes).forEach(id => {
    event.remove({id: id})
    event.custom(recipes[id]).id(id)
  })
  console.info('Empirecraft writing: paper, book, TFC paper finishing and handbook recipes restored')
})
