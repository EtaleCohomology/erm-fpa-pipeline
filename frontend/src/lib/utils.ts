// クラス名をつなげる小さな補助関数(shadcn/ui の cn の簡易版)
export function cn(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(' ')
}
