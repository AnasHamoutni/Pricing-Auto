import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function Pricing() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Tarification</h2>
        <p className="text-muted-foreground mt-2">
          Générez vos tables tarifaires
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Construction de la table tarifaire</CardTitle>
          <CardDescription>
            Appliquez les chargements et générez votre grille
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Interface de tarification à implémenter
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
