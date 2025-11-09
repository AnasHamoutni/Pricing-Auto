import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function DataMapping() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Mapping des champs</h2>
        <p className="text-muted-foreground mt-2">
          Associez vos colonnes source au schéma cible
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Configuration du mapping</CardTitle>
          <CardDescription>
            Définissez les règles de transformation de vos données
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Interface de mapping à implémenter
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
