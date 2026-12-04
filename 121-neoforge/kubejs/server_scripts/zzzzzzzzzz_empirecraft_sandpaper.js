// priority: -310
// Наждачная бумага Create принимает все пески пака, включая пески TFC.
// В 1.21.1 цветных подтегов c:sand/* в паке нет, поэтому пески перечислены предметами.
ServerEvents.recipes(event => {
  const sands = colorless => colorless
    ? ['minecraft:sand', 'tfc:sand/white', 'tfc:sand/yellow', 'tfc:sand/black',
       'tfc:sand/green', 'tfc:sand/brown']
    : ['minecraft:red_sand', 'tfc:sand/red', 'tfc:sand/pink']
  const paper = (id, list, result) => {
    event.remove({id: id})
    event.shapeless(Item.of(result), [Item.of('minecraft:paper'), ...list.map(item => Item.of(item))]).id(id)
  }
  paper('create:crafting/materials/sand_paper', sands(true), 'create:sand_paper')
  paper('create:crafting/materials/red_sand_paper', sands(false), 'create:red_sand_paper')
  console.info('Empirecraft abrasives: sandpaper recipes accept TFC and vanilla sands')
})
